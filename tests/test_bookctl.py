#!/usr/bin/env python3
"""Integration tests for scripts/bookctl.py. Run: python tests/test_bookctl.py -v"""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CTL = ROOT / "scripts" / "bookctl.py"

RATIONALE = ("The scene earns its turn because the choice costs the protagonist something "
             "concrete and the consequences carry into the next scene without strain.")
NOTES = ("I read the full draft and the four reports; the continuity issue is real and "
         "verified against the ledger, so revision is required before any approval.")


def run(*args, expect=0):
    p = subprocess.run([sys.executable, str(CTL), *map(str, args)], capture_output=True, text=True)
    if expect is not None and p.returncode != expect:
        raise AssertionError(f"cmd {args} exit {p.returncode} (wanted {expect})\n{p.stdout}\n{p.stderr}")
    return p


def scorecard(scores=None, **over):
    dims = {}
    names = ["story_coherence", "continuity", "character_consistency", "narrative_engagement",
             "emotional_impact", "pacing", "dialogue", "language_quality", "genre_alignment",
             "factual_accuracy", "depth_and_resonance"]
    base = [8, 8, 8, 8, 7, 8, 8, 8, 8, 8, 7]
    for i, n in enumerate(names):
        s = (scores or {}).get(n, base[i])
        dims[n] = {"score": s, "rationale": RATIONALE}
    sc = {"reviews_completed": ["literary_reviewer", "continuity", "language_editor", "fact_checker",
                          "deep_reader"],
          "recheck_after_revision": False, "dimensions": dims, "critical_failures": [],
          "orchestrator_notes": NOTES}
    sc.update(over)
    return sc


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name) / "book"
        run("init", self.dir, "--title", "Test Book", "--category", "fiction", "--genre", "mystery")
        self.sc_path = Path(self.tmp.name) / "sc.json"
        self.draft = Path(self.tmp.name) / "draft.md"

    def tearDown(self):
        self.tmp.cleanup()

    def to_writing(self, chapters=3):
        run("approve-gate", self.dir, "brief", "--by-user")
        run("set-phase", self.dir, "foundation")
        run("approve-gate", self.dir, "story_bible", "--by-user")
        run("set-phase", self.dir, "planning")
        run("plan-chapters", self.dir, chapters)
        run("approve-gate", self.dir, "outline", "--by-user")
        run("set-phase", self.dir, "writing")

    def write_draft(self, n, text=None):
        self.draft.write_text(text or f"## Chapter {n}: Title\n\n" + ("The rain fell on the quiet town. " * 40),
                              encoding="utf-8")

    def reports_for(self, d, n, verdict="PASS", critical="[]", skip=(), body_head=None):
        """Create the per-chapter report files the gate looks for (files over memory)."""
        st = json.loads((Path(d) / "state.json").read_text())
        cyc = st["chapters"][str(n)]["cycle"]
        folder = Path(d) / "reports" / f"ch_{n:02d}"
        folder.mkdir(parents=True, exist_ok=True)
        for prefix in ["reviewer", "deep_reader", "continuity", "language", "fact"]:
            if prefix in skip:
                continue
            head = body_head or (f"---\nreport: {prefix}\nsubject: chapter {n}\ncycle: {cyc}\n"
                                 f"inputs_read: [story_bible.md, draft]\nverdict: {verdict}\n"
                                 f"critical_failures: {critical}\nconfidence: high\n---\n")
            (folder / f"{prefix}_c{cyc}.md").write_text(head + "Body of the report.\n", encoding="utf-8")

    def gate(self, sc, n=1, expect=None, reports=True):
        if reports:
            self.reports_for(self.dir, n)
        self.sc_path.write_text(json.dumps(sc), encoding="utf-8")
        return run("gate", self.dir, n, self.sc_path, expect=expect)

    def pass_chapter(self, n):
        run("begin", self.dir, n)
        self.write_draft(n)
        run("submit", self.dir, n, "--file", self.draft)
        self.gate(scorecard(), n, expect=0)
        run("approve", self.dir, n)


class TestScaffold(Base):
    def test_init_creates_all_fifteen_files_and_state(self):
        for f in ["project_brief.md", "story_bible.md", "genre_research.md", "character_profiles.md",
                  "world_building.md", "master_story_outline.md", "chapter_outline.md",
                  "continuity_ledger.md", "unresolved_plot_threads.md", "writing_style_guide.md",
                  "chapter_summaries.md", "reviewer_feedback.md", "revision_history.md",
                  "manuscript.md", "project_progress.md", "state.json"]:
            self.assertTrue((self.dir / f).exists(), f)
        self.assertIn("Test Book", (self.dir / "project_brief.md").read_text())

    def test_double_init_refused(self):
        run("init", self.dir, "--title", "x", "--category", "fiction", expect=1)


class TestPhases(Base):
    def test_cannot_skip_phase_or_enter_without_approval(self):
        run("set-phase", self.dir, "writing", expect=1)
        run("set-phase", self.dir, "foundation", expect=1)  # brief not approved

    def test_user_gate_requires_by_user_flag(self):
        run("approve-gate", self.dir, "brief", expect=1)
        run("approve-gate", self.dir, "brief", "--by-user")

    def test_cannot_write_without_outline_or_chapters(self):
        run("approve-gate", self.dir, "brief", "--by-user")
        run("set-phase", self.dir, "foundation")
        run("approve-gate", self.dir, "story_bible", "--by-user")
        run("set-phase", self.dir, "planning")
        run("set-phase", self.dir, "writing", expect=1)  # outline gate missing

    def test_begin_requires_writing_phase(self):
        run("begin", self.dir, 1, expect=1)


class TestChapterLoop(Base):
    def test_happy_path_and_manuscript_rebuild(self):
        self.to_writing()
        self.pass_chapter(1)
        ms = (self.dir / "manuscript.md").read_text()
        self.assertIn("Chapter 1", ms)
        run("verify", self.dir)

    def test_chapters_must_be_written_in_order(self):
        self.to_writing()
        run("begin", self.dir, 2, expect=1)

    def test_approve_without_gate_is_refused(self):
        self.to_writing()
        run("begin", self.dir, 1)
        self.write_draft(1)
        run("submit", self.dir, 1, "--file", self.draft)
        run("approve", self.dir, 1, expect=1)

    def test_draft_changed_after_gate_cannot_be_approved(self):
        self.to_writing()
        run("begin", self.dir, 1)
        self.write_draft(1)
        run("submit", self.dir, 1, "--file", self.draft)
        self.gate(scorecard(), 1, expect=0)
        st = json.loads((self.dir / "state.json").read_text())
        st["chapters"]["1"]["draft_hash"] = "tampered"
        (self.dir / "state.json").write_text(json.dumps(st))
        run("approve", self.dir, 1, expect=1)


class TestGateLogic(Base):
    """Scenario D/C mechanics: scores never override editorial failures."""

    def start(self):
        self.to_writing()
        run("begin", self.dir, 1)
        self.write_draft(1)
        run("submit", self.dir, 1, "--file", self.draft)

    def test_high_average_but_critical_continuity_failure_blocks(self):
        self.start()
        sc = scorecard({"continuity": 8})  # even with a high continuity number
        sc["critical_failures"] = [{"type": "continuity_break", "where": "scene 2 para 5",
                                    "detail": "key given away in ch2", "resolved": False}]
        out = self.gate(sc, expect=2).stdout
        self.assertIn("BLOCKED_CRITICAL", out)
        self.assertIn("continuity_break", out)

    def test_low_critical_dimension_blocks_even_if_mean_high(self):
        self.start()
        out = self.gate(scorecard({"continuity": 5, "pacing": 10, "language_quality": 10,
                                   "dialogue": 10, "genre_alignment": 10}), expect=2).stdout
        self.assertIn("REVISION_REQUIRED", out)
        self.assertIn("continuity = 5", out)

    def test_score_four_or_below_is_hard_block(self):
        self.start()
        out = self.gate(scorecard({"emotional_impact": 4}), expect=2).stdout
        self.assertIn("BLOCKED_CRITICAL", out)

    def test_emotionally_weak_chapter_fails_on_emotion_not_grammar(self):
        self.start()  # Scenario D mechanics: language 9, emotion 5
        out = self.gate(scorecard({"language_quality": 9, "emotional_impact": 5}), expect=2).stdout
        self.assertIn("emotional_impact = 5", out)

    def test_missing_rationale_invalid(self):
        self.start()
        sc = scorecard()
        sc["dimensions"]["pacing"]["rationale"] = "fine"
        out = self.gate(sc, expect=2).stdout
        self.assertIn("INVALID_SCORECARD", out)

    def test_na_rules(self):
        self.start()
        sc = scorecard()
        sc["dimensions"]["pacing"] = {"na": True, "rationale": "not applicable to this chapter at all"}
        self.assertIn("cannot be marked N/A", self.gate(sc, expect=2).stdout)
        sc = scorecard()
        sc["dimensions"]["factual_accuracy"] = {"na": True, "rationale": "Fiction chapter with no real-world claims whatsoever."}
        self.gate(sc, expect=0)  # fiction may use N/A for facts

    def test_missing_reviews_and_notes_block(self):
        self.start()
        sc = scorecard(reviews_completed=["literary_reviewer"], orchestrator_notes="ok")
        out = self.gate(sc, expect=2).stdout
        self.assertIn("INCOMPLETE_REVIEW", out)
        self.assertIn("Reviews not completed", out)
        self.assertIn("orchestrator_notes", out)
        self.gate(scorecard(), expect=0)  # same draft, corrected scorecard: allowed

    def test_uniform_scores_warn(self):
        self.start()
        sc = scorecard({n: 8 for n in ["story_coherence", "continuity", "character_consistency",
                                       "narrative_engagement", "emotional_impact", "pacing", "dialogue",
                                       "language_quality", "genre_alignment", "factual_accuracy",
                                       "depth_and_resonance"]})
        out = self.gate(sc, expect=0).stdout
        self.assertIn("rubber-stamping", out)
        # warnings are not decoration: approval is refused until acknowledged with a reason
        self.assertIn("gate raised warnings", run("approve", self.dir, 1, expect=1).stderr)
        run("approve", self.dir, 1, "--ack-warnings", "short", expect=1)
        run("approve", self.dir, 1, "--ack-warnings",
            "Re-read the draft; every dimension genuinely sits at eight for this short chapter")
        self.assertIn("Gate warnings acknowledged", (self.dir / "revision_history.md").read_text())

    def test_third_failed_cycle_escalates(self):
        self.start()
        bad = scorecard({"emotional_impact": 5})
        self.gate(bad, expect=2)
        out = ""
        for i in range(2):
            self.write_draft(1, "## Chapter 1\n\n" + "New text revised. " * 60 + str(i))
            run("submit", self.dir, 1, "--file", self.draft)
            out = self.gate({**bad, "recheck_after_revision": True}, expect=2).stdout
        self.assertIn('"verdict": "ESCALATE"', out)

    def test_revision_needs_recheck_flag(self):
        self.start()
        self.gate(scorecard({"emotional_impact": 5}), expect=2)
        self.write_draft(1, "## Chapter 1\n\nRevised text. " * 60)
        run("submit", self.dir, 1, "--file", self.draft)
        out = self.gate(scorecard(), expect=2).stdout  # cycle 2 without recheck
        self.assertIn("INCOMPLETE_REVIEW", out)
        self.assertIn("re-checked", out)
        # chapter stays in review on the SAME draft, no wasted cycle; fix the scorecard and re-run
        self.gate(scorecard(recheck_after_revision=True), expect=0)

    def test_nonfiction_factual_accuracy_floor(self):
        d = Path(self.tmp.name) / "nf"
        run("init", d, "--title", "NF", "--category", "nonfiction")
        run("approve-gate", d, "brief", "--by-user"); run("set-phase", d, "foundation")
        run("approve-gate", d, "story_bible", "--by-user"); run("set-phase", d, "planning")
        run("plan-chapters", d, 1); run("approve-gate", d, "outline", "--by-user")
        run("set-phase", d, "writing"); run("begin", d, 1)
        self.write_draft(1); run("submit", d, 1, "--file", self.draft)
        self.reports_for(d, 1)
        sc = scorecard(); sc["dimensions"]["factual_accuracy"] = {"na": True, "rationale": "no facts here at all really"}
        self.sc_path.write_text(json.dumps(sc))
        self.assertIn("cannot be N/A for non-fiction", run("gate", d, 1, self.sc_path, expect=2).stdout)
        self.sc_path.write_text(json.dumps(scorecard({"factual_accuracy": 7})))
        out = run("gate", d, 1, self.sc_path, expect=2).stdout
        self.assertIn("factual_accuracy below 8", out)


class TestDeepReader(Base):
    """The Deep Reader's dimension and review are enforced by the gate."""

    def start(self):
        self.to_writing()
        run("begin", self.dir, 1)
        self.write_draft(1)
        run("submit", self.dir, 1, "--file", self.draft)

    def test_technically_perfect_but_empty_chapter_is_blocked(self):
        self.start()
        out = self.gate(scorecard({"language_quality": 10, "pacing": 9, "story_coherence": 9,
                                   "continuity": 9, "depth_and_resonance": 5}), expect=2).stdout
        self.assertIn("depth_and_resonance = 5", out)
        self.assertIn("REVISION_REQUIRED", out)

    def test_deep_reader_review_required(self):
        self.start()
        sc = scorecard(reviews_completed=["literary_reviewer", "continuity", "language_editor",
                                          "fact_checker"])
        out = self.gate(sc, expect=2).stdout
        self.assertIn("INCOMPLETE_REVIEW", out)
        self.assertIn("deep_reader", out)

    def test_dimension_cannot_be_marked_na(self):
        self.start()
        sc = scorecard()
        sc["dimensions"]["depth_and_resonance"] = {"na": True, "rationale": "this scene has no depth to speak of here"}
        self.assertIn("cannot be marked N/A", self.gate(sc, expect=2).stdout)

    def test_missing_dimension_invalid_on_new_projects(self):
        self.start()
        sc = scorecard(); del sc["dimensions"]["depth_and_resonance"]
        self.assertIn("Missing dimension: depth_and_resonance", self.gate(sc, expect=2).stdout)

    def test_legacy_projects_keep_the_original_rubric(self):
        self.start()
        st = json.loads((self.dir / "state.json").read_text())
        st.pop("rubric_version"); (self.dir / "state.json").write_text(json.dumps(st))
        sc = scorecard(reviews_completed=["literary_reviewer", "continuity", "language_editor",
                                          "fact_checker"])
        del sc["dimensions"]["depth_and_resonance"]
        self.gate(sc, expect=0)


class TestLockingAndReopen(Base):
    def test_tampering_detected(self):
        self.to_writing(); self.pass_chapter(1)
        ap = self.dir / "chapters" / "ch_01_approved.md"
        ap.write_text(ap.read_text() + "\nSneaky edit.")
        out = run("verify", self.dir, expect=2).stdout
        self.assertIn("modified outside the revision process", out)

    def test_reopen_requires_reason_and_authority_and_logs_downstream(self):
        self.to_writing(); self.pass_chapter(1); self.pass_chapter(2)
        run("reopen", self.dir, 1, "--reason", "short", "--authorized-by", "user", expect=1)
        run("reopen", self.dir, 1, "--reason", "User changed the protagonist's backstory in act one", expect=1)
        run("reopen", self.dir, 1, "--reason", "User changed the protagonist's backstory in act one",
            "--authorized-by", "user")
        hist = (self.dir / "revision_history.md").read_text()
        self.assertIn("REOPEN Chapter 1", hist)
        self.assertIn("['2']", hist)  # downstream approved chapter flagged for re-verification
        self.assertIn("revision", run("status", self.dir).stdout)
        self.assertNotIn("Chapter 1:", (self.dir / "manuscript.md").read_text())
        # history is preserved: re-submission gets a NEW draft number and the old approved text is archived
        self.write_draft(1, "## Chapter 1: Title\n\nRevised after the canon change. " * 30)
        run("submit", self.dir, 1, "--file", self.draft)
        self.assertTrue((self.dir / "chapters" / "ch_01_draft_v1.md").exists())
        self.assertTrue((self.dir / "chapters" / "ch_01_draft_v2.md").exists())
        self.gate(scorecard(recheck_after_revision=True), 1, expect=0)  # fresh 3-cycle budget
        run("approve", self.dir, 1)
        self.assertTrue(list((self.dir / "chapters").glob("ch_01_approved_superseded_*.md")))
        run("verify", self.dir)

    def test_cannot_complete_with_unapproved_chapters(self):
        self.to_writing(2); self.pass_chapter(1)
        run("set-phase", self.dir, "final_review", expect=1)   # ch2 not approved: cannot even enter review
        run("set-phase", self.dir, "complete", expect=1)


class TestEvidence(Base):
    """Reviews must exist as report files; the Orchestrator may not ignore a BLOCK."""

    def start(self):
        self.to_writing()
        run("begin", self.dir, 1)
        self.write_draft(1)
        run("submit", self.dir, 1, "--file", self.draft)

    def test_missing_report_file_is_incomplete_review(self):
        self.start()
        self.reports_for(self.dir, 1, skip=("deep_reader",))
        self.sc_path.write_text(json.dumps(scorecard()))
        out = run("gate", self.dir, 1, self.sc_path, expect=2).stdout
        self.assertIn("INCOMPLETE_REVIEW", out)
        self.assertIn("No report file for 'deep_reader'", out)

    def test_report_without_envelope_rejected(self):
        self.start()
        self.reports_for(self.dir, 1, body_head="No envelope here, just vibes.\n")
        self.sc_path.write_text(json.dumps(scorecard()))
        self.assertIn("missing the report envelope", run("gate", self.dir, 1, self.sc_path, expect=2).stdout)

    def test_block_verdict_cannot_be_ignored(self):
        self.start()
        self.reports_for(self.dir, 1, verdict="BLOCK", critical="[continuity_break: para 3]")
        self.sc_path.write_text(json.dumps(scorecard()))
        out = run("gate", self.dir, 1, self.sc_path, expect=2).stdout
        self.assertIn("raised a BLOCK/critical failure that the scorecard does not record", out)

    def test_recheck_needs_current_cycle_reports(self):
        self.start()
        self.gate(scorecard({"emotional_impact": 5}), expect=2)             # cycle 1 fails
        self.write_draft(1, "## Chapter 1\n\nRevised text for the second cycle. " * 40)
        run("submit", self.dir, 1, "--file", self.draft)
        self.sc_path.write_text(json.dumps(scorecard(recheck_after_revision=True)))
        out = run("gate", self.dir, 1, self.sc_path, expect=2).stdout        # only c1 reports exist
        self.assertIn("re-check required after revision", out)
        self.gate(scorecard(recheck_after_revision=True), expect=0)           # helper writes c2 reports

    def test_scorecard_for_wrong_chapter_refused(self):
        self.start()
        sc = scorecard(); sc["chapter"] = 7
        self.sc_path.write_text(json.dumps(sc))
        self.assertIn("not chapter 1", run("gate", self.dir, 1, self.sc_path, expect=1).stderr)


class TestTextHygieneAndProvenance(Base):
    def test_process_comments_never_reach_manuscript_or_wordcount(self):
        self.to_writing()
        run("begin", self.dir, 1)
        self.write_draft(1, "<!-- Pre-Write Checklist: " + "files read " * 50 + "-->\n## Chapter 1: T\n\n" + "Real words here. " * 10)
        run("submit", self.dir, 1, "--file", self.draft)
        st = json.loads((self.dir / "state.json").read_text())
        self.assertLess(st["chapters"]["1"]["draft_words"], 40)   # comment words not counted
        self.gate(scorecard(), expect=0)
        run("approve", self.dir, 1)
        self.assertNotIn("Pre-Write", (self.dir / "manuscript.md").read_text())
        run("verify", self.dir)

    def test_provenance_logged_and_by_flag(self):
        self.to_writing()
        run("begin", self.dir, 1)
        self.write_draft(1)
        run("submit", self.dir, 1, "--file", self.draft, "--by", "user")
        self.gate(scorecard(), expect=0)
        run("approve", self.dir, 1)
        log = (self.dir / "provenance_log.md").read_text()
        self.assertIn("ch 1 approved", log)
        self.assertIn("draft by: user", log)

    def test_authorship_mode_defaults_drive_provenance(self):
        d = Path(self.tmp.name) / "eo"
        run("init", d, "--title", "EO", "--category", "fiction", "--authorship", "editor_only",
            "--publication", "self_publish")
        st = json.loads((d / "state.json").read_text())
        self.assertEqual(st["authorship_mode"], "editor_only")
        self.assertIn("editor_only", (d / "provenance_log.md").read_text())

    def test_target_words_progress_reporting(self):
        run("approve-gate", self.dir, "brief", "--by-user"); run("set-phase", self.dir, "foundation")
        run("approve-gate", self.dir, "story_bible", "--by-user"); run("set-phase", self.dir, "planning")
        run("plan-chapters", self.dir, 2, "--target-words", 10000)
        run("approve-gate", self.dir, "outline", "--by-user"); run("set-phase", self.dir, "writing")
        self.pass_chapter(1)
        out = run("wordcount", self.dir).stdout
        self.assertIn("Target 10000", out)
        self.assertIn("outside the +/-10% band", out)   # ~240-word chapter vs 5000-word plan


class TestScan(Base):
    def scan_file(self, text, expect):
        f = Path(self.tmp.name) / "s.md"
        f.write_text(text, encoding="utf-8")
        return run("scan", self.dir, "--file", f, expect=expect).stdout

    def test_clean_text_passes(self):
        out = self.scan_file("## Chapter 1: A\n\nShe walked to the door and listened. Nothing moved in the hall. "
                             "Then, far off, a kettle began to tick as it cooled.\n", 0)
        self.assertNotIn("ERROR", out)

    def test_catches_mechanical_errors(self):
        out = self.scan_file('<!-- note -->\nIt was the the end. TODO fix this [NEEDS SOURCE]. "Hello," she said. '
                             'And “then” he said it\u2019s fine.\n', 2)
        for needle in ("process comment", "repeated word 'the the'", "placeholder 'TODO'",
                       "placeholder '[NEEDS SOURCE]'", "mixed straight and curly"):
            self.assertIn(needle, out)

    def test_ai_tell_census_and_repetition_are_warnings_not_errors(self):
        text = "## Chapter 1: A\n\n" + ("She felt a mix of emotions and a sense of dread. "
               "It was a testament to something. ") * 6
        out = self.scan_file(text, 0)
        self.assertIn("AI-tell phrases", out)
        self.assertIn("repeated phrasing", out)

    def test_style_sheet_violation_is_an_error(self):
        ss = self.dir / "style_sheet.md"
        ss.write_text(ss.read_text() + "- Ilan Venn | avoid: Illan, Ilann\n")
        out = self.scan_file("Illan waited at the slip.\n", 2)
        self.assertIn("style-sheet violation: 'Illan'", out)

    def test_chapter_heading_order(self):
        out = self.scan_file("## Chapter 2: A\n\ntext\n\n## Chapter 1: B\n\ntext\n", 2)
        self.assertIn("out of order", out)


class TestFinalPipeline(Base):
    """Professional sequence: developmental -> line -> copyedit -> proofread -> signoff."""

    def rep(self, name):
        p = Path(self.tmp.name) / name
        p.write_text("Report for this editorial stage. " * 12, encoding="utf-8")
        return p

    def setUp(self):
        super().setUp()
        self.to_writing(1)
        self.pass_chapter(1)
        run("set-phase", self.dir, "final_review")

    def advance(self, n=3):
        for i in range(n):
            run("final-stage", self.dir, "--report", self.rep(f"r{i}.md"))

    def to_proofread_ready(self):
        self.advance(3)                                    # developmental, line, copyedit -> proofread
        run("export", self.dir, "--format", "md")          # fresh export during the proofread stage
        run("scan", self.dir)

    def test_cannot_skip_to_signoff(self):
        run("approve-gate", self.dir, "final_editor", expect=1)
        run("final-stage", self.dir, "--report", "nope.md", expect=1)             # needs a real report
        self.advance(1)
        run("approve-gate", self.dir, "final_editor", expect=1)

    def test_proofread_needs_fresh_export_and_clean_scan(self):
        self.advance(3)
        run("final-stage", self.dir, "--report", self.rep("p.md"), expect=1)       # no export yet
        run("export", self.dir, "--format", "md")
        run("final-stage", self.dir, "--report", self.rep("p.md"), expect=1)       # no scan yet
        run("scan", self.dir)
        ms = self.dir / "manuscript.md"
        ms.write_text(ms.read_text() + "\nA late edit.\n")                       # changed after export/scan
        run("final-stage", self.dir, "--report", self.rep("p.md"), expect=1)

    def test_full_pipeline_then_complete_needs_user(self):
        self.to_proofread_ready()
        run("final-stage", self.dir, "--report", self.rep("proof.md"))
        run("approve-gate", self.dir, "final_user", "--by-user", expect=1)          # editor first
        run("approve-gate", self.dir, "final_editor")
        run("approve-gate", self.dir, "final_user", expect=1)                       # needs --by-user
        run("set-phase", self.dir, "complete", expect=1)                            # user not yet
        run("approve-gate", self.dir, "final_user", "--by-user")
        run("set-phase", self.dir, "complete")
        self.assertIn("phase: complete", run("status", self.dir).stdout)

    def test_reopen_after_signoff_sends_book_back_and_withdraws_signoffs(self):
        self.to_proofread_ready()
        run("final-stage", self.dir, "--report", self.rep("proof.md"))
        run("approve-gate", self.dir, "final_editor")
        run("approve-gate", self.dir, "final_user", "--by-user")
        run("set-phase", self.dir, "complete")
        # a typo-level fix after completion: back to proofread, sign-offs withdrawn, export/scan stale
        run("reopen", self.dir, 1, "--reason", "Typo found in the final proofread of chapter one",
            "--authorized-by", "orchestrator", "--level", "copy")
        st = json.loads((self.dir / "state.json").read_text())
        self.assertEqual(st["phase"], "final_review")
        self.assertEqual(st["final_stage"], "proofread")
        self.assertNotIn("final_editor", st["approvals"]); self.assertNotIn("export", st)
        # a structural change goes all the way back
        self.write_draft(1, "## Chapter 1: Title\n\nA revised chapter after the change. " * 30)
        run("submit", self.dir, 1, "--file", self.draft)
        self.gate(scorecard(recheck_after_revision=True), expect=0)
        run("approve", self.dir, 1)
        run("reopen", self.dir, 1, "--reason", "The act structure needs rebalancing in this chapter",
            "--authorized-by", "user", "--level", "structural")
        self.assertEqual(json.loads((self.dir / "state.json").read_text())["final_stage"], "developmental")

    def test_phases_only_move_forward(self):
        run("set-phase", self.dir, "writing", expect=1)


class TestLint(Base):
    def test_overdue_thread_detected(self):  # Scenario E mechanics
        self.to_writing(); self.pass_chapter(1)
        thr = self.dir / "unresolved_plot_threads.md"
        thr.write_text(thr.read_text() +
                       "- T001 | opened: ch1 | status: open | due: ch1 | Who sent the letter? | resolution: n/a\n")
        (self.dir / "chapter_summaries.md").write_text("## Chapter 1: Title\nSummary.\n")
        out = run("lint", self.dir, expect=2).stdout
        self.assertIn("T001 is OVERDUE", out)

    def test_resolved_needs_resolution_and_due_needed(self):
        thr = self.dir / "unresolved_plot_threads.md"
        thr.write_text(thr.read_text() +
                       "- T002 | opened: ch1 | status: resolved | due: ch3 | Where is the key? \n"
                       "- T003 | opened: ch1 | status: open | due: none | Ghost thread\n")
        out = run("lint", self.dir, expect=2).stdout
        self.assertIn("T002 marked resolved without a resolution", out)
        self.assertIn("T003 has no due chapter", out)

    def test_properly_planned_thread_passes_and_ledger_format(self):
        self.to_writing()
        thr = self.dir / "unresolved_plot_threads.md"
        thr.write_text(thr.read_text() +
                       "- T004 | opened: ch1 | status: open | due: ch3 | Who sent the letter? | resolution: n/a\n")
        led = self.dir / "continuity_ledger.md"
        led.write_text(led.read_text() +
                       "- [F001] ch:1 | type: object | Mara | Mara holds the brass key | status: established\n")
        run("lint", self.dir)
        led.write_text(led.read_text() + "- [F001] ch:2 | type: fact | x | duplicate id | status: established\n")
        self.assertIn("duplicate id F001", run("lint", self.dir, expect=2).stdout)

    def test_missing_summary_flagged(self):
        self.to_writing(); self.pass_chapter(1)
        self.assertIn("no entry in chapter_summaries", run("lint", self.dir, expect=2).stdout)


class TestResumeAndOutput(Base):
    def test_resume_after_pack_unpack(self):  # Scenario G mechanics
        self.to_writing(); self.pass_chapter(1)
        z = Path(self.tmp.name) / "book.zip"
        run("pack", self.dir, "--out", z)
        out_dir = Path(self.tmp.name) / "restored"
        with zipfile.ZipFile(z) as zf:
            zf.extractall(out_dir)
        restored = out_dir / "book"
        out = run("resume", restored).stdout
        self.assertIn("RESUME BRIEFING", out)
        self.assertIn("NEXT ACTION: chapter 2", out)
        self.assertIn("ch_01_approved.md", out)
        self.assertIn("Integrity OK", out)

    def test_wordcount_and_export(self):
        self.to_writing(); self.pass_chapter(1)
        self.assertIn("Approved total:", run("wordcount", self.dir).stdout)
        run("export", self.dir, "--format", "md")
        try:
            import docx  # noqa
        except ImportError:
            self.skipTest("python-docx not installed")
        out = run("export", self.dir, "--format", "docx").stdout
        self.assertIn(".docx", out)


class TestAdaptiveStyleSystem(Base):
    """Dynamic Writing Style Bible (20 sections) scaffolding, lint, and strict style-check."""

    def test_init_creates_adaptive_style_bible_with_all_twenty_sections(self):
        sb = self.dir / "adaptive_writing_style_bible.md"
        self.assertTrue(sb.exists())
        out = run("style-check", self.dir).stdout
        self.assertIn("20/20 present, 0/20 populated", out)
        strict = run("style-check", self.dir, "--strict", expect=2).stdout
        self.assertIn("status is still DRAFT", strict)

    def test_style_check_detects_missing_section_and_lint_flags_it(self):
        sb = self.dir / "adaptive_writing_style_bible.md"
        text = sb.read_text(encoding="utf-8").replace("## 14. Character-Specific Voice Profiles", "## 14. Voices")
        sb.write_text(text, encoding="utf-8")
        sc_out = run("style-check", self.dir, expect=2).stdout
        self.assertIn("MISSING: ## 14. Character-Specific Voice Profiles", sc_out)
        lint_out = run("lint", self.dir, expect=2).stdout
        self.assertIn("missing required section: ## 14. Character-Specific Voice Profiles", lint_out)

    def test_style_check_strict_passes_when_populated_and_approved(self):
        sb = self.dir / "adaptive_writing_style_bible.md"
        text = sb.read_text(encoding="utf-8").replace("status: DRAFT", "status: APPROVED", 1)
        lines = []
        for line in text.splitlines():
            lines.append(line)
            if line.startswith("## ") and line[3].isdigit():
                lines.append("Specific book-tailored guidance and rationale for this dimension.")
        sb.write_text("\n".join(lines) + "\n", encoding="utf-8")
        out = run("style-check", self.dir, "--strict").stdout
        self.assertIn("20/20 present, 20/20 populated", out)

    def test_resume_lists_adaptive_writing_style_bible(self):
        out = run("resume", self.dir).stdout
        self.assertIn("adaptive_writing_style_bible.md", out)

    def test_legacy_project_without_style_bible_still_lints_cleanly(self):
        (self.dir / "adaptive_writing_style_bible.md").unlink()
        st_path = self.dir / "state.json"
        st = json.loads(st_path.read_text(encoding="utf-8"))
        st.pop("style_system_version", None)
        st_path.write_text(json.dumps(st), encoding="utf-8")
        self.assertIn("Lint OK.", run("lint", self.dir).stdout)


class TestReviewDepartment(Base):
    """Multi-Agent Review Department 10-file scaffolding and 15-point QC verification."""

    def test_review_init_creates_all_ten_files_and_preserves_existing(self):
        out = run("review-init", self.dir).stdout
        self.assertIn("10 created, 0 preserved", out)
        rd = self.dir / "reports" / "review_dept"
        guide = rd / "review_department_guidelines.md"
        self.assertIn("Test Book", guide.read_text(encoding="utf-8"))
        hist = rd / "review_history.md"
        hist.write_text(hist.read_text(encoding="utf-8") + "\nCustom note.\n", encoding="utf-8")
        out2 = run("review-init", self.dir).stdout
        self.assertIn("0 created, 10 preserved", out2)
        self.assertIn("Custom note.", hist.read_text(encoding="utf-8"))

    def test_review_check_requires_all_ten_files_and_strict_checks_qc(self):
        run("review-init", self.dir)
        self.assertIn("files: 10/10 | QC checklist: 0/15", run("review-check", self.dir).stdout)
        strict_fail = run("review-check", self.dir, "--strict", expect=2).stdout
        self.assertIn("15-point QC checklist incomplete", strict_fail)
        self.assertIn("still DRAFT", strict_fail)
        rd = self.dir / "reports" / "review_dept"
        guide = rd / "review_department_guidelines.md"
        guide.write_text(guide.read_text(encoding="utf-8").replace("- [ ] ", "- [x] "), encoding="utf-8")
        for rep in ("whole_book_evaluation.md", "publication_readiness_report.md"):
            p = rd / rep
            p.write_text(p.read_text(encoding="utf-8").replace("status: DRAFT", "status: APPROVED", 1), encoding="utf-8")
        self.assertIn("QC checklist: 15/15", run("review-check", self.dir, "--strict").stdout)
        (rd / "reader_interest_analysis.md").unlink()
        self.assertIn("MISSING: reports/review_dept/reader_interest_analysis.md",
                      run("review-check", self.dir, expect=2).stdout)


if __name__ == "__main__":
    unittest.main()

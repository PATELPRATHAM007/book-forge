#!/usr/bin/env python3
"""bookctl - deterministic project controller for the Book Forge skill.

Language models are good at editorial judgment and bad at bookkeeping. This
script does the bookkeeping: project scaffolding, state tracking, approval
gates, chapter locking (hash-verified), ledger/thread linting, manuscript
compilation, export and packing. It never makes editorial decisions.

Usage: python bookctl.py <command> [args]   (run with -h for the list)
"""
import argparse
import datetime as dt
import hashlib
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
TEMPLATE_DIR = SKILL_DIR / "templates"

REQUIRED_FILES = [
    "project_brief.md", "story_bible.md", "genre_research.md",
    "character_profiles.md", "world_building.md", "master_story_outline.md",
    "chapter_outline.md", "continuity_ledger.md", "unresolved_plot_threads.md",
    "writing_style_guide.md", "chapter_summaries.md", "reviewer_feedback.md",
    "revision_history.md", "manuscript.md", "project_progress.md",
]

EXTRA_FILES = ["provenance_log.md", "style_sheet.md", "adaptive_writing_style_bible.md"]   # created by init; part of the working record
STYLE_BIBLE_SECTIONS = [
    "1. Book Identity",
    "2. Genre and Subgenre",
    "3. Target Audience",
    "4. Narrative Perspective",
    "5. Narrative Voice",
    "6. Language Complexity",
    "7. Sentence and Paragraph Characteristics",
    "8. Emotional Expression Framework",
    "9. Philosophical Depth",
    "10. Dialogue Style",
    "11. Description Style",
    "12. Pacing Framework",
    "13. Literary Techniques",
    "14. Character-Specific Voice Profiles",
    "15. Genre Conventions",
    "16. Writing Restrictions",
    "17. Scene-Level Adaptation Rules",
    "18. Examples of Preferred Writing",
    "19. Examples of Writing to Avoid",
    "20. Consistency Rules",
]
REVIEW_DEPT_FILES = [
    "review_department_guidelines.md",
    "chapter_wise_review_reports.md",
    "whole_book_evaluation.md",
    "reader_interest_analysis.md",
    "strengths_and_weaknesses.md",
    "publication_readiness_report.md",
    "review_disagreement_log.md",
    "revision_priority_tracker.md",
    "review_history.md",
    "chapter_quality_tracker.md",
]
PHASES = ["discovery", "foundation", "planning", "writing", "final_review", "complete"]
USER_GATES = ["brief", "story_bible", "outline"]
GATE_REQUIRES_PHASE = {"brief": "discovery", "story_bible": "foundation", "outline": "planning"}

DIMENSIONS_V1 = [
    "story_coherence", "continuity", "character_consistency", "narrative_engagement",
    "emotional_impact", "pacing", "dialogue", "language_quality", "genre_alignment",
    "factual_accuracy",
]
# rubric v2 adds the Deep Reader's dimension: emotional/psychological/thematic depth,
# judged relative to what the chapter is trying to be (never demanded of every scene).
DIMENSIONS_V2 = DIMENSIONS_V1 + ["depth_and_resonance"]
DIMENSIONS = DIMENSIONS_V2  # superset, used for "unknown dimension" checks
CRITICAL_DIMENSIONS = ["story_coherence", "continuity", "character_consistency"]
NA_ALLOWED = {"dialogue", "factual_accuracy"}

MIN_ANY = 6            # no scored dimension may fall below this
MIN_CRITICAL = 7       # critical dimensions
MIN_MEAN = 7.5         # mean of scored dimensions
MIN_FACT_NONFICTION = 8
BLOCKING_SCORE = 4     # a score at or below this is a hard block
MAX_CYCLES = 3         # after this many failed cycles, escalate instead of looping
MIN_RATIONALE_WORDS = 12
MIN_NOTES_WORDS = 20

FINAL_STAGES = ["developmental", "line", "copyedit", "proofread", "signoff"]
AUTHORSHIP_MODES = ["full_draft", "co_write", "editor_only"]
PUBLICATION_INTENTS = ["undecided", "personal", "self_publish", "traditional"]
# review key (as used in scorecards) -> report file prefix in reports/ch_NN/
REVIEW_PREFIX = {"literary_reviewer": "reviewer", "continuity": "continuity", "language_editor": "language",
                 "deep_reader": "deep_reader", "fact_checker": "fact"}
MUST_BE_CURRENT_CYCLE = {"literary_reviewer", "continuity"}   # re-check after every revision

CRITICAL_FAILURE_TYPES = {
    "continuity_break", "plot_logic_break", "character_betrayal", "world_rule_violation",
    "canon_override_without_approval", "approved_chapter_modified", "pov_or_tense_break",
    "user_constraint_violation", "unsupported_factual_claim", "fabricated_source",
    "dropped_thread_unlogged", "outline_deviation_unapproved",
}

REQUIRED_REVIEWS_V1 = ["literary_reviewer", "continuity", "language_editor"]
REQUIRED_REVIEWS_V2 = REQUIRED_REVIEWS_V1 + ["deep_reader"]
# Projects created before the Deep Reader existed carry no rubric_version and keep rubric v1.


# ----------------------------------------------------------------- helpers
def now():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


COMMENT_RE = re.compile(r"<!--.*?-->", re.S)


def strip_comments(text: str) -> str:
    """Process comments (pre-write checklists, revision notes) are not manuscript text."""
    return COMMENT_RE.sub("", text)


def words(text: str) -> int:
    return len(re.findall(r"\b[\w'’-]+\b", strip_comments(text)))


def die(msg, code=1):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def load(proj: Path) -> dict:
    sp = proj / "state.json"
    if not sp.exists():
        die(f"No state.json in {proj}. Run `init` first or point at the project folder.")
    return json.loads(sp.read_text(encoding="utf-8"))


def save(proj: Path, st: dict):
    (proj / "state.json").write_text(json.dumps(st, indent=2, ensure_ascii=False), encoding="utf-8")


def log(st, msg):
    st.setdefault("log", []).append(f"{now()} {msg}")


def ch_key(n) -> str:
    return str(int(n))


def ch_rec(st, n) -> dict:
    rec = st["chapters"].get(ch_key(n))
    if rec is None:
        die(f"Chapter {n} is not in the plan. Use `plan-chapters` first.")
    return rec


def pad(n) -> str:
    return f"{int(n):02d}"


def append_file(path: Path, text: str):
    with path.open("a", encoding="utf-8") as f:
        f.write(text)


# ---------------------------------------------------------------- commands
def cmd_init(a):
    proj = Path(a.dir)
    if (proj / "state.json").exists():
        die(f"{proj} already contains a project.")
    proj.mkdir(parents=True, exist_ok=True)
    for sub in ("chapters", "reports"):
        (proj / sub).mkdir(exist_ok=True)
    subs = {"{{TITLE}}": a.title, "{{CATEGORY}}": a.category, "{{GENRE}}": a.genre or "TBD",
            "{{DATE}}": now(), "{{AUTHORSHIP}}": a.authorship, "{{PUBLICATION}}": a.publication}
    for name in REQUIRED_FILES + EXTRA_FILES:
        src = TEMPLATE_DIR / name
        text = src.read_text(encoding="utf-8") if src.exists() else f"# {name}\n"
        for k, v in subs.items():
            text = text.replace(k, v)
        (proj / name).write_text(text, encoding="utf-8")
    st = {
        "title": a.title, "category": a.category, "genre": a.genre or "", "created": now(),
        "phase": "discovery", "approvals": {}, "autonomy": "every_chapter", "rubric_version": 2,
        "style_system_version": 1,
        "authorship_mode": a.authorship, "publication_intent": a.publication,
        "total_chapters": 0, "target_words": 0, "chapters": {}, "log": [],
    }
    log(st, f"Project initialised (authorship_mode={a.authorship}, publication={a.publication}).")
    save(proj, st)
    print(f"Initialised '{a.title}' ({a.category}) at {proj}")
    print(f"Authorship mode: {a.authorship} | publication intent: {a.publication}")
    if a.publication in ("self_publish", "traditional", "undecided"):
        print("NOTE: read references/ai-authorship-and-rights.md before any publication step: "
              "platform AI-disclosure rules and copyright human-authorship rules apply.")
    print("Next: Phase 1 discovery -> fill project_brief.md, then `approve-gate brief --by-user`.")


def cmd_set_phase(a):
    proj = Path(a.dir); st = load(proj)
    if a.phase not in PHASES:
        die(f"Phase must be one of {PHASES}")
    idx_new, idx_old = PHASES.index(a.phase), PHASES.index(st["phase"])
    if idx_new > idx_old + 1:
        die(f"Cannot skip from '{st['phase']}' to '{a.phase}'. Phases are sequential.")
    if idx_new < idx_old:
        die("Phases only move forward. To fix a finished chapter use `reopen` (it moves a "
            "completed book back to final_review automatically).")
    if idx_new > idx_old:
        needed = {"foundation": ["brief"], "planning": ["brief", "story_bible"],
                  "writing": ["brief", "story_bible", "outline"]}.get(a.phase, [])
        missing = [g for g in needed if g not in st["approvals"]]
        if missing:
            die(f"Cannot enter '{a.phase}': user approvals missing for {missing}.")
        if a.phase == "writing" and st["total_chapters"] == 0:
            die("Cannot enter 'writing' with no chapters planned (`plan-chapters`).")
        unapproved = [k for k, v in st["chapters"].items() if v["status"] != "approved"]
        if a.phase in ("final_review", "complete") and unapproved:
            die(f"Cannot enter '{a.phase}': chapters not approved: {sorted(unapproved, key=int)}")
        if a.phase == "final_review":
            st["final_stage"] = FINAL_STAGES[0]
        if a.phase == "complete":
            need = [g for g in ("final_editor", "final_user") if g not in st["approvals"]]
            if need or st.get("final_stage") != "signoff":
                die("Cannot complete: need the Final Manuscript Editor sign-off AND the user's final "
                    f"confirmation, reached through every editorial stage. Missing: {need or 'stage signoff'}.")
    st["phase"] = a.phase
    log(st, f"Phase -> {a.phase}")
    save(proj, st)
    print(f"Phase is now: {a.phase}" + (f" (editorial stage: {st['final_stage']})" if a.phase == "final_review" else ""))


def cmd_approve_gate(a):
    proj = Path(a.dir); st = load(proj)
    allowed = USER_GATES + ["final_editor", "final_user"]
    if a.gate not in allowed:
        die(f"Gate must be one of {allowed}")
    need = GATE_REQUIRES_PHASE.get(a.gate)
    if need and st["phase"] != need:
        die(f"Gate '{a.gate}' is approved during phase '{need}' (current: {st['phase']}).")
    if a.gate in ("final_editor", "final_user"):
        if st["phase"] != "final_review":
            die(f"Gate '{a.gate}' is recorded during phase 'final_review' (current: {st['phase']}).")
        if st.get("final_stage") != "signoff":
            die(f"Gate '{a.gate}' needs the editorial stages finished (now: {st.get('final_stage')}); "
                "see `final-stage`.")
    if a.gate == "final_user" and "final_editor" not in st["approvals"]:
        die("Record the Final Manuscript Editor's PUBLICATION-READY sign-off first.")
    if (a.gate in USER_GATES or a.gate == "final_user") and not a.by_user:
        die("User gates require the user's explicit approval. Re-run with --by-user "
            "only after the user has said yes in the conversation.")
    st["approvals"][a.gate] = {"at": now(), "note": a.note or ""}
    log(st, f"Gate approved: {a.gate}. {a.note or ''}")
    save(proj, st)
    print(f"Gate '{a.gate}' recorded.")


def cmd_plan_chapters(a):
    proj = Path(a.dir); st = load(proj)
    if st["phase"] not in ("planning", "writing"):
        die("Chapters are planned during the planning phase.")
    for n in range(1, a.count + 1):
        st["chapters"].setdefault(ch_key(n), {"status": "planned", "cycle": 0})
    if a.count < st["total_chapters"]:
        removable = [k for k in st["chapters"] if int(k) > a.count]
        if any(st["chapters"][k]["status"] != "planned" for k in removable):
            die("Cannot reduce chapter count below chapters that are already in progress/approved.")
        for k in removable:
            del st["chapters"][k]
    st["total_chapters"] = a.count
    if a.target_words:
        st["target_words"] = a.target_words
    log(st, f"Planned {a.count} chapters" + (f", target {a.target_words} words." if a.target_words else "."))
    save(proj, st)
    extra = f" Target {st['target_words']} words (~{st['target_words'] // a.count} per chapter)." if st.get("target_words") else \
        " (No target length set: use --target-words; see references/market-and-length.md.)"
    print(f"{a.count} chapters in the plan.{extra}")


def cmd_begin(a):
    proj = Path(a.dir); st = load(proj)
    if st["phase"] != "writing":
        die(f"Chapter work happens in phase 'writing' (current: {st['phase']}).")
    n = int(a.chapter); rec = ch_rec(st, n)
    if n > 1 and st["chapters"].get(ch_key(n - 1), {}).get("status") != "approved":
        die(f"Chapter {n-1} is not approved yet. Chapters are written in order so each "
            "one is written against the true, approved state of the book.")
    if rec["status"] == "approved":
        die(f"Chapter {n} is approved and locked. Use `reopen` with a documented reason.")
    rec["status"] = "drafting"
    log(st, f"Chapter {n} begun.")
    save(proj, st)
    print(f"Chapter {n} -> drafting. Writer: read the Chapter Brief and the Pre-Write Checklist first.")


def cmd_submit(a):
    proj = Path(a.dir); st = load(proj)
    n = int(a.chapter); rec = ch_rec(st, n)
    if rec["status"] not in ("drafting", "revision"):
        die(f"Chapter {n} is '{rec['status']}', expected drafting/revision.")
    src = Path(a.file)
    if not src.exists():
        die(f"{src} not found")
    rec["cycle"] += 1
    dest = proj / "chapters" / f"ch_{pad(n)}_draft_v{rec['cycle']}.md"
    shutil.copy(src, dest)
    rec["draft"] = str(dest.relative_to(proj))
    rec["draft_hash"] = sha(dest)
    rec["draft_words"] = words(dest.read_text(encoding="utf-8"))
    rec["status"] = "in_review"
    rec.pop("gate", None)
    rec["drafted_by"] = a.by or {"full_draft": "ai", "co_write": "mixed", "editor_only": "user"}.get(
        st.get("authorship_mode", "full_draft"), "ai")
    log(st, f"Chapter {n} draft v{rec['cycle']} submitted ({rec['draft_words']} words, by {rec['drafted_by']}).")
    save(proj, st)
    print(f"Saved {dest.name} ({rec['draft_words']} words). Status: in_review (cycle {rec['cycle']}).")


def evaluate_scorecard(sc: dict, category: str, cycle: int, hash_ok: bool = True, version: int = 2,
                       extra_process=None):
    problems, warnings = [], []
    dims = sc.get("dimensions", {})
    required_dims = DIMENSIONS_V2 if version >= 2 else DIMENSIONS_V1
    required_reviews = REQUIRED_REVIEWS_V2 if version >= 2 else REQUIRED_REVIEWS_V1
    for d in required_dims:
        if d not in dims:
            problems.append(f"Missing dimension: {d}")
    scored = {}
    for d, v in dims.items():
        if d not in DIMENSIONS:
            warnings.append(f"Unknown dimension ignored: {d}")
            continue
        rationale = (v.get("rationale") or "").strip()
        if v.get("na"):
            if d not in NA_ALLOWED:
                problems.append(f"{d} cannot be marked N/A.")
            if d == "factual_accuracy" and category == "nonfiction":
                problems.append("factual_accuracy cannot be N/A for non-fiction.")
            if words(rationale) < 6:
                problems.append(f"{d}: N/A needs a one-sentence justification.")
            continue
        s = v.get("score")
        if not isinstance(s, int) or not 1 <= s <= 10:
            problems.append(f"{d}: score must be an integer 1-10.")
            continue
        if words(rationale) < MIN_RATIONALE_WORDS:
            problems.append(f"{d}: written rationale required (>= {MIN_RATIONALE_WORDS} words). "
                            "A number without editorial reasoning is not a review.")
        scored[d] = s
    if problems:
        return {"verdict": "INVALID_SCORECARD", "problems": problems, "warnings": warnings}

    reasons = []
    # 1. critical failures override every score
    open_cf = [c for c in sc.get("critical_failures", []) if not c.get("resolved")]
    for c in open_cf:
        t = c.get("type")
        if t not in CRITICAL_FAILURE_TYPES:
            warnings.append(f"Unrecognised critical failure type '{t}' (still treated as blocking).")
        reasons.append(f"Open critical failure: {t} - {c.get('where', '?')}")
    # 2. thresholds
    for d, s in scored.items():
        if s <= BLOCKING_SCORE:
            reasons.append(f"{d} = {s} (<= {BLOCKING_SCORE} is a hard block)")
        elif s < MIN_ANY:
            reasons.append(f"{d} = {s} (minimum {MIN_ANY})")
    for d in CRITICAL_DIMENSIONS:
        if scored.get(d, 0) < MIN_CRITICAL:
            reasons.append(f"{d} = {scored.get(d)} (critical dimension, minimum {MIN_CRITICAL})")
    if category == "nonfiction" and scored.get("factual_accuracy", 0) < MIN_FACT_NONFICTION:
        reasons.append(f"factual_accuracy below {MIN_FACT_NONFICTION} for non-fiction")
    mean = sum(scored.values()) / len(scored)
    if mean < MIN_MEAN:
        reasons.append(f"mean {mean:.2f} < {MIN_MEAN}")
    # 3. process integrity (fixable without a new draft: chapter stays in review)
    process = []
    done = set(sc.get("reviews_completed", []))
    need = set(required_reviews)
    if "factual_accuracy" in scored:
        need.add("fact_checker")
    missing = need - done
    if missing:
        process.append(f"Reviews not completed: {sorted(missing)}")
    if cycle > 1 and not sc.get("recheck_after_revision"):
        process.append("Revised draft must be re-checked by Reviewer and Continuity agents.")
    if not hash_ok:
        process.append("Scorecard reviewed a different draft than the one on record.")
    process.extend(extra_process or [])
    if words(sc.get("orchestrator_notes", "")) < MIN_NOTES_WORDS:
        process.append(f"orchestrator_notes (>= {MIN_NOTES_WORDS} words of editorial judgment) missing.")
    if len(set(scored.values())) == 1 and len(scored) > 4:
        warnings.append("All dimensions have an identical score: looks like rubber-stamping.")
    verdict = "PASS_ELIGIBLE"
    if reasons:
        verdict = "BLOCKED_CRITICAL" if open_cf or any("hard block" in r for r in reasons) \
            else "REVISION_REQUIRED"
        if cycle >= MAX_CYCLES:
            verdict = "ESCALATE"
            reasons.append(f"{cycle} review cycles used: escalate to the Orchestrator/user "
                           "(possible outline or story-architecture problem) instead of looping.")
        reasons += process
    elif process:
        verdict = "INCOMPLETE_REVIEW"
        reasons = process
    return {"verdict": verdict, "mean": round(mean, 2), "reasons": reasons, "warnings": warnings,
            "scores": scored}


def report_files(proj: Path, n: int, prefix: str):
    """reports/ch_NN/<prefix>_c<K>.md  ->  {K: path}   (K = absolute draft number)"""
    out = {}
    d = proj / "reports" / f"ch_{pad(n)}"
    if d.is_dir():
        for p in d.glob(f"{prefix}_c*.md"):
            m = re.fullmatch(rf"{prefix}_c(\d+)\.md", p.name)
            if m:
                out[int(m.group(1))] = p
    return out


def check_evidence(proj: Path, n: int, rec: dict, sc: dict) -> list:
    """Reviews must exist as REPORT FILES (files over memory), with the protocol envelope, and the
    Orchestrator may not ignore a BLOCK/critical failure that a report raised."""
    problems = []
    cur = rec["cycle"]
    crit_declared = bool(sc.get("critical_failures"))
    for key in sc.get("reviews_completed", []):
        prefix = REVIEW_PREFIX.get(key)
        if not prefix:
            continue
        files = report_files(proj, n, prefix)
        usable = {k: p for k, p in files.items() if k <= cur}
        if not usable:
            problems.append(f"No report file for '{key}': expected reports/ch_{pad(n)}/{prefix}_c{cur}.md")
            continue
        if key in MUST_BE_CURRENT_CYCLE and cur not in usable:
            problems.append(f"'{key}' has no report for draft v{cur} (re-check required after revision): "
                            f"reports/ch_{pad(n)}/{prefix}_c{cur}.md")
            continue
        latest = usable[max(usable)]
        txt = latest.read_text(encoding="utf-8")
        head = txt.split("---")[1] if txt.count("---") >= 2 else txt[:1500]
        if "inputs_read:" not in head or "verdict:" not in head:
            problems.append(f"{latest.name}: missing the report envelope (inputs_read / verdict).")
            continue
        if max(usable) == cur:
            v = re.search(r"verdict:\s*(\w+)", head)
            cf = re.search(r"critical_failures:\s*\[(.*?)\]", head, re.S)
            if ((v and v.group(1).upper() == "BLOCK") or (cf and cf.group(1).strip())) and not crit_declared:
                problems.append(f"{latest.name} raised a BLOCK/critical failure that the scorecard does not "
                                "record. List it under critical_failures (mark resolved only after the re-check).")
    return problems


def cmd_gate(a):
    proj = Path(a.dir); st = load(proj)
    n = int(a.chapter); rec = ch_rec(st, n)
    if rec["status"] != "in_review":
        die(f"Chapter {n} is '{rec['status']}'; submit a draft first.")
    sc = json.loads(Path(a.scorecard).read_text(encoding="utf-8"))
    if "chapter" in sc and int(sc["chapter"]) != n:
        die(f"Scorecard is for chapter {sc['chapter']}, not chapter {n}.")
    hash_ok = sc.get("draft_sha256", rec["draft_hash"]) == rec["draft_hash"]
    version = st.get("rubric_version", 1)
    extra = check_evidence(proj, n, rec, sc) if version >= 2 else []
    res = evaluate_scorecard(sc, st["category"], rec["cycle"] - rec.get("base_cycle", 0), hash_ok,
                             version, extra)
    rec["gate"] = {"verdict": res["verdict"], "at": now(), "mean": res.get("mean"),
                   "draft_hash": rec["draft_hash"], "warnings": res.get("warnings", [])}
    if res["verdict"] not in ("INVALID_SCORECARD", "INCOMPLETE_REVIEW"):
        shutil.copy(a.scorecard, proj / "reports" / f"ch_{pad(n)}_scorecard_v{rec['cycle']}.json")
    log(st, f"Chapter {n} gate (cycle {rec['cycle']}): {res['verdict']}")
    if res["verdict"] in ("REVISION_REQUIRED", "BLOCKED_CRITICAL", "ESCALATE"):
        rec["status"] = "revision"
    save(proj, st)
    print(json.dumps(res, indent=2, ensure_ascii=False))
    if res["verdict"] in ("INVALID_SCORECARD", "INCOMPLETE_REVIEW"):
        print("\nThe chapter stays in review: complete the missing process/scorecard items and re-run "
              "`gate` on the same draft (this does not use up a review cycle).")
    else:
        print("\nThis is a mechanical check. PASS_ELIGIBLE means the chapter MAY be approved; "
              "only the Main Orchestrator approves (`approve`).")
    sys.exit(0 if res["verdict"] == "PASS_ELIGIBLE" else 2)


def build_manuscript(proj: Path, st: dict) -> str:
    parts = [f"# {st['title']}\n"]
    for n in sorted(map(int, st["chapters"])):
        rec = st["chapters"][ch_key(n)]
        if rec["status"] == "approved":
            parts.append(strip_comments((proj / rec["approved"]).read_text(encoding="utf-8")).strip() + "\n")
    return "\n\n".join(parts)


def compile_manuscript(proj: Path, st: dict):
    (proj / "manuscript.md").write_text(build_manuscript(proj, st), encoding="utf-8")


def cmd_approve(a):
    proj = Path(a.dir); st = load(proj)
    n = int(a.chapter); rec = ch_rec(st, n)
    g = rec.get("gate")
    if rec["status"] != "in_review" or not g or g["verdict"] != "PASS_ELIGIBLE":
        die("Approval requires a PASS_ELIGIBLE gate result on the current draft.")
    if g["draft_hash"] != rec["draft_hash"]:
        die("Draft changed after the gate ran. Re-run review and gate.")
    if g.get("warnings"):
        if len(a.ack_warnings.split()) < 8:
            die("The gate raised warnings:\n  - " + "\n  - ".join(g["warnings"]) +
                "\nRe-read your scores. If you stand by them, re-run with "
                "--ack-warnings \"<why the scores are right, >= 8 words>\" (it is logged). "
                "If not, correct the scorecard and re-run `gate`.")
        append_file(proj / "revision_history.md",
                    f"\n## {now()} - Gate warnings acknowledged, Chapter {n}\n"
                    f"- Warnings: {g['warnings']}\n- Orchestrator: {a.ack_warnings}\n")
    ap = proj / "chapters" / f"ch_{pad(n)}_approved.md"
    if ap.exists():  # a reopened chapter: keep the superseded approved text for the audit trail
        shutil.copy(ap, proj / "chapters" / f"ch_{pad(n)}_approved_superseded_v{rec['cycle']-1}.md")
    shutil.copy(proj / rec["draft"], ap)
    rec.update({"status": "approved", "approved": str(ap.relative_to(proj)),
                "approved_hash": sha(ap), "approved_at": now(),
                "approved_words": rec["draft_words"]})
    compile_manuscript(proj, st)
    log(st, f"Chapter {n} APPROVED and locked.")
    append_file(proj / "provenance_log.md",
                f"- {now()} | ch {n} approved | draft by: {rec.get('drafted_by', '?')} | "
                f"review cycles: {rec['cycle'] - rec.get('base_cycle', 0)} | authorship mode: "
                f"{st.get('authorship_mode', 'full_draft')} | human decisions: gates {sorted(st['approvals'])}\n")
    save(proj, st)
    print(f"Chapter {n} approved and locked. manuscript.md rebuilt. "
          "Now update: chapter_summaries.md, continuity_ledger.md, unresolved_plot_threads.md, "
          "project_progress.md, then run `lint`.")


def cmd_reopen(a):
    proj = Path(a.dir); st = load(proj)
    n = int(a.chapter); rec = ch_rec(st, n)
    if rec["status"] != "approved":
        die(f"Chapter {n} is not approved; nothing to reopen.")
    if not a.reason or len(a.reason.split()) < 6:
        die("A documented reason (>= 6 words) is required to reopen an approved chapter.")
    if not a.authorized_by:
        die("State who authorised this (--authorized-by orchestrator|user).")
    rec["status"] = "revision"
    rec["base_cycle"] = rec["cycle"]   # draft numbering stays absolute; the 3-cycle budget restarts
    rec.pop("gate", None)
    stage_note = ""
    if st["phase"] in ("final_review", "complete"):
        # editorial stages assume the earlier ones are finished: a change sends the book back
        cur = st.get("final_stage", "developmental")
        target = {"structural": "developmental", "content": "line", "copy": None}[a.level]
        if a.level == "copy":
            target = "proofread" if cur == "signoff" else cur
        if target and FINAL_STAGES.index(target) < FINAL_STAGES.index(cur):
            st["final_stage"] = target
        elif st["phase"] == "complete":
            st["final_stage"] = target or "proofread"
        st["phase"] = "final_review"
        for g in ("final_editor", "final_user"):
            st["approvals"].pop(g, None)
        for k in ("export", "scan", "proofread_sha"):
            st.pop(k, None)
        stage_note = f"\n- Editorial stage reset to: {st['final_stage']} (sign-offs withdrawn; export/scan must be redone)"
    append_file(proj / "revision_history.md",
                f"\n## {now()} - REOPEN Chapter {n}\n- Authorised by: {a.authorized_by}\n"
                f"- Level: {a.level}\n- Reason: {a.reason}\n- Downstream chapters to re-verify: "
                f"{[k for k in st['chapters'] if int(k) > n and st['chapters'][k]['status'] == 'approved']}"
                f"{stage_note}\n")
    log(st, f"Chapter {n} REOPENED ({a.level}) by {a.authorized_by}: {a.reason}")
    compile_manuscript(proj, st)
    save(proj, st)
    print(f"Chapter {n} reopened ({a.level}). Downstream approved chapters must be re-verified by the "
          "Continuity Agent before the book can be completed." + (stage_note.replace("\n- ", "\n") if stage_note else ""))


def cmd_verify(a):
    proj = Path(a.dir); st = load(proj)
    bad = []
    for k, rec in st["chapters"].items():
        if rec["status"] == "approved":
            p = proj / rec["approved"]
            if not p.exists():
                bad.append(f"Chapter {k}: approved file missing")
            elif sha(p) != rec["approved_hash"]:
                bad.append(f"Chapter {k}: approved text was modified outside the revision process "
                           "(critical failure: approved_chapter_modified)")
    ms = proj / "manuscript.md"
    if ms.exists() and not bad:
        if ms.read_text(encoding="utf-8") != build_manuscript(proj, st):
            bad.append("manuscript.md does not match the approved chapters "
                       "(run `export` to rebuild it; never hand-edit manuscript.md).")
    if bad:
        print("INTEGRITY PROBLEMS:"); [print(" -", b) for b in bad]; sys.exit(2)
    print("Integrity OK: approved chapters and manuscript match the lock records.")


LEDGER_RE = re.compile(r"^- \[(?P<id>[A-Z]\d{3,})\] ch:(?P<ch>\d+) \| type: (?P<type>[\w-]+) \|"
                       r" (?P<subject>[^|]+) \| (?P<stmt>[^|]+?)(?: \| status: (?P<status>[\w-]+))?\s*$")
THREAD_RE = re.compile(r"^- (?P<id>T\d{3,}) \| opened: ch(?P<opened>\d+) \| status: (?P<status>[\w-]+)"
                       r" \| due: (?P<due>ch\d+|book-end|series|none) \| (?P<desc>[^|]+?)"
                       r"(?: \| resolution: (?P<res>ch\d+|n/a))?\s*$")
THREAD_STATUSES = {"open", "resolved", "carried", "dropped-intentional"}


def cmd_final_stage(a):
    """Professional editorial sequence for Phase 5: developmental -> line -> copyedit -> proofread -> signoff."""
    proj = Path(a.dir); st = load(proj)
    if st["phase"] != "final_review":
        die(f"Editorial stages run in phase 'final_review' (current: {st['phase']}).")
    cur = st.get("final_stage", FINAL_STAGES[0])
    if cur == "signoff":
        die("Already at signoff: record `approve-gate final_editor`, then the user's `final_user`.")
    unapproved = [k for k, v in st["chapters"].items() if v["status"] != "approved"]
    if unapproved:
        die(f"Chapters awaiting re-approval: {sorted(unapproved, key=int)}. Finish the chapter loop first.")
    rep = Path(a.report)
    if not rep.is_absolute() and not rep.exists():
        rep = proj / rep
    if not rep.exists() or rep.stat().st_size < 200:
        die(f"Stage '{cur}' needs its report file (>= 200 bytes): {a.report}")
    ms = proj / "manuscript.md"
    if cur == "proofread":
        ex, sc = st.get("export"), st.get("scan")
        cur_sha = sha(ms)
        if not ex or ex.get("stage") != "proofread" or ex.get("sha") != cur_sha:
            die("The proofread must be done on a FRESH export made during this stage "
                "(`export --format docx`), unchanged since.")
        if not sc or sc.get("sha") != cur_sha or sc.get("errors", 1) != 0:
            die("Run `scan <dir>` on the final manuscript and clear every error-level finding first.")
        st["proofread_sha"] = cur_sha
    nxt = FINAL_STAGES[FINAL_STAGES.index(cur) + 1]
    st.setdefault("stage_reports", {})[cur] = str(rep.relative_to(proj)) if proj in rep.parents else str(rep)
    st["final_stage"] = nxt
    log(st, f"Editorial stage '{cur}' completed -> '{nxt}'")
    save(proj, st)
    print(f"Stage '{cur}' complete. Now: {nxt}.")


AI_TELLS = [
    "a testament to", "tapestry", "symphony of", "little did", "couldn't help but",
    "breath she didn't know", "breath he didn't know", "heart pounded in her chest",
    "heart pounded in his chest", "shivers down", "eyes sparkled", "eyes twinkled",
    "the air was thick with", "time seemed to slow", "a sense of", "something shifted",
    "a mix of emotions", "mix of emotions", "and in that moment", "little did they know",
    "let out a breath", "released a breath", "a wave of", "washed over her", "washed over him",
    "dance of", "navigate the", "in the realm of", "delve", "myriad", "bustling",
]
ALLOWED_REPEATS = {"that that", "had had", "bye bye", "no no", "so so", "very very", "ha ha", "knock knock"}


def style_sheet_variants(proj: Path):
    """style_sheet.md lines:  - Ilan Venn | avoid: Illan, Ilann   -> {variant: canonical}"""
    out = {}
    p = proj / "style_sheet.md"
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^- (.+?) \| avoid: (.+)$", line.strip())
            if m:
                for v in m.group(2).split(","):
                    if v.strip():
                        out[v.strip()] = m.group(1).strip()
    return out


def scan_text(text: str, variants=None):
    """Heuristic mechanical QA. Returns (errors, warnings, info). NOT a substitute for a human proofreader."""
    errors, warns, info = [], [], []
    raw = text
    if COMMENT_RE.search(raw):
        errors.append(f"{len(COMMENT_RE.findall(raw))} HTML process comment(s) in the text (strip before publication)")
    text = strip_comments(raw)
    for marker in ("[NEEDS SOURCE]", "TODO", "TBD", "XXX", "FIXME", "lorem ipsum", "[CITATION", "[INSERT"):
        c = len(re.findall(re.escape(marker), text, re.I if marker.islower() else 0))
        if c:
            errors.append(f"placeholder '{marker}' x{c}")
    for m in re.finditer(r"\b(\w+)\s+\1\b", text, re.I):
        if m.group(0).lower() not in ALLOWED_REPEATS:
            errors.append(f"repeated word '{m.group(0)}' near: ...{text[max(0, m.start()-25):m.end()+25].strip()}...")
            if len([e for e in errors if e.startswith('repeated word')]) >= 8:
                errors.append("(more repeated words suppressed)"); break
    straight_d, curly_d = text.count('"'), text.count("“") + text.count("”")
    straight_s = len(re.findall(r"(?<=\w)'(?=\w)", text)); curly_s = text.count("’")
    if straight_d and curly_d:
        errors.append(f"mixed straight and curly double quotes ({straight_d} straight / {curly_d} curly)")
    if straight_s and curly_s:
        errors.append(f"mixed straight and curly apostrophes ({straight_s} straight / {curly_s} curly)")
    if text.count("“") != text.count("”"):
        errors.append(f"unbalanced curly double quotes ({text.count('“')} open / {text.count('”')} close)")
    paras = [p for p in re.split(r"\n\s*\n", text) if p.strip()]
    odd = [p.strip()[:40] for p in paras if straight_d and p.count('"') % 2 == 1 and not p.lstrip().startswith("#")]
    if odd:
        warns.append(f"{len(odd)} paragraph(s) with an odd number of straight quotes (legal only when dialogue "
                     f"continues into the next paragraph): first: '{odd[0]}...'")
    if re.search(r"[ \t]{2,}\S", re.sub(r"^[ \t]+", "", text, flags=re.M)):
        warns.append("double spaces inside paragraphs")
    if re.search(r"\n{4,}", text):
        warns.append("runs of 3+ blank lines")
    breaks = set(re.findall(r"^\s*(\*\s?\*\s?\*|\*\*\*|---|#\s?#\s?#|~+)\s*$", text, re.M))
    if len(breaks) > 1:
        warns.append(f"inconsistent scene-break markers: {sorted(breaks)}")
    heads = [int(h) for h in re.findall(r"^##\s+Chapter\s+(\d+)", text, re.M)]
    if heads and heads != sorted(set(heads)):
        errors.append(f"chapter headings out of order or duplicated: {heads}")
    elif heads and heads != list(range(heads[0], heads[0] + len(heads))):
        warns.append(f"chapter numbering has gaps: {heads}")
    nwords = words(text)
    low = text.lower()
    tells = {t: low.count(t) for t in AI_TELLS if low.count(t)}
    if tells:
        tot = sum(tells.values())
        (warns if tot > max(3, nwords // 4000) else info).append(
            f"AI-tell phrases x{tot} ({nwords} words): " + ", ".join(f"'{k}' x{v}" for k, v in sorted(tells.items(), key=lambda kv: -kv[1])[:8]))
    sents = [x.strip() for x in re.split(r"(?<=[.!?])[\"”’']?\s+", re.sub(r"^#.*$", "", text, flags=re.M)) if x.strip()]
    openers = {}
    for x in sents:
        w = re.findall(r"[A-Za-z']+", x)
        if w:
            openers[w[0].lower()] = openers.get(w[0].lower(), 0) + 1
    if len(sents) >= 20:
        top, cnt = max(openers.items(), key=lambda kv: kv[1])
        share = cnt / len(sents)
        if share > 0.22 and top not in ("the",):
            warns.append(f"sentence-opener repetition: '{top}' starts {share:.0%} of sentences")
        lens = [len(re.findall(r"\w+", x)) for x in sents]
        mean = sum(lens) / len(lens)
        sd = (sum((l - mean) ** 2 for l in lens) / len(lens)) ** 0.5
        info.append(f"{len(sents)} sentences, mean {mean:.1f} words, spread {sd:.1f}")
        if len(sents) >= 40 and sd < 4.0:
            warns.append(f"uniform sentence length (spread {sd:.1f}): rhythm may read mechanical")
    toks = re.findall(r"[a-z']+", low)
    grams = {}
    for i in range(len(toks) - 5):
        g = " ".join(toks[i:i + 6])
        grams[g] = grams.get(g, 0) + 1
    rep = [(g, c) for g, c in grams.items() if c >= 3]
    if rep:
        rep.sort(key=lambda gc: -gc[1])
        warns.append("repeated phrasing: " + "; ".join(f"'{g}' x{c}" for g, c in rep[:4]))
    for var, canon in (variants or {}).items():
        c = len(re.findall(rf"\b{re.escape(var)}\b", text))
        if c:
            errors.append(f"style-sheet violation: '{var}' x{c} (use '{canon}')")
    info.append(f"{nwords} words")
    return errors, warns, info


def cmd_scan(a):
    proj = Path(a.dir); st = load(proj)
    target = Path(a.file) if a.file else proj / "manuscript.md"
    if not target.exists():
        die(f"{target} not found")
    text = target.read_text(encoding="utf-8")
    errors, warns, info = scan_text(text, style_sheet_variants(proj))
    print(f"SCAN {target.name}")
    for i in info:
        print("  info:", i)
    for w in warns:
        print("  WARN:", w)
    for e in errors:
        print("  ERROR:", e)
    if not a.file:   # scanning the manuscript is recorded: the proofread stage requires a clean, current scan
        st["scan"] = {"sha": sha(target), "errors": len(errors), "at": now()}
        save(proj, st)
    print("Heuristic checks only; a human (or a fresh-eyes proofreading pass) is still required."
          if not errors else "\nFix the error-level findings, then re-run.")
    sys.exit(2 if errors else 0)


def inspect_style_bible(proj: Path) -> dict:
    """Inspect adaptive_writing_style_bible.md for required 20 sections and population."""
    sb = proj / "adaptive_writing_style_bible.md"
    if not sb.exists():
        return {"exists": False, "status": "", "missing_sections": list(STYLE_BIBLE_SECTIONS),
                "populated_sections": [], "empty_sections": list(STYLE_BIBLE_SECTIONS)}
    raw = sb.read_text(encoding="utf-8")
    head = raw.split("---")[1] if raw.count("---") >= 2 else raw[:800]
    m_st = re.search(r"^status:\s*([A-Za-z_-]+)", head, re.M)
    status = m_st.group(1).upper() if m_st else "UNKNOWN"
    sections = {}
    cur_num = None
    buf = []
    for line in raw.splitlines():
        m = re.match(r"^##\s+(\d+)\.\s*(.+?)\s*$", line)
        if m:
            if cur_num is not None:
                sections[cur_num] = (sections[cur_num][0], "\n".join(buf))
            cur_num = int(m.group(1))
            sections[cur_num] = (m.group(2).strip(), "")
            buf = []
        elif re.match(r"^##\s+", line):
            if cur_num is not None:
                sections[cur_num] = (sections[cur_num][0], "\n".join(buf))
                cur_num = None
            buf = []
        elif cur_num is not None:
            buf.append(line)
    if cur_num is not None:
        sections[cur_num] = (sections[cur_num][0], "\n".join(buf))
    missing, populated, empty = [], [], []
    for sec in STYLE_BIBLE_SECTIONS:
        num, title = sec.split(".", 1)
        idx = int(num)
        found = sections.get(idx)
        if not found or title.strip().lower() not in found[0].lower():
            missing.append(sec)
            continue
        body = strip_comments(found[1]).strip()
        if body:
            populated.append(sec)
        else:
            empty.append(sec)
    return {"exists": True, "status": status, "missing_sections": missing,
            "populated_sections": populated, "empty_sections": empty}


def cmd_style_check(a):
    proj = Path(a.dir); st = load(proj)
    res = inspect_style_bible(proj)
    if not res["exists"]:
        print("STYLE BIBLE MISSING: adaptive_writing_style_bible.md not found.")
        sys.exit(2)
    present = len(STYLE_BIBLE_SECTIONS) - len(res["missing_sections"])
    print(f"STYLE BIBLE: {st['title']} | status: {res['status']} | "
          f"sections: {present}/{len(STYLE_BIBLE_SECTIONS)} present, "
          f"{len(res['populated_sections'])}/{len(STYLE_BIBLE_SECTIONS)} populated")
    for sec in res["missing_sections"]:
        print(f"  MISSING: ## {sec}")
    for sec in res["empty_sections"]:
        print(f"  EMPTY:   ## {sec}")
    bad = bool(res["missing_sections"])
    if a.strict and (res["status"] == "DRAFT" or res["empty_sections"]):
        bad = True
        if res["status"] == "DRAFT":
            print("  STRICT: status is still DRAFT (approve after Phase 2 completion).")
    sys.exit(2 if bad else 0)


def cmd_review_init(a):
    """Scaffold the 10 persistent Multi-Agent Review Department files under reports/review_dept/."""
    proj = Path(a.dir); st = load(proj)
    rd_dir = proj / "reports" / "review_dept"
    rd_dir.mkdir(parents=True, exist_ok=True)
    subs = {"{{TITLE}}": st.get("title", "Untitled"), "{{CATEGORY}}": st.get("category", "fiction"),
            "{{GENRE}}": st.get("genre") or "TBD", "{{DATE}}": now()}
    created, preserved = 0, 0
    for name in REVIEW_DEPT_FILES:
        dest = rd_dir / name
        if dest.exists() and not a.force:
            preserved += 1
            continue
        src = TEMPLATE_DIR / "review_dept" / name
        text = src.read_text(encoding="utf-8") if src.exists() else f"# {name}\n"
        for k, v in subs.items():
            text = text.replace(k, v)
        dest.write_text(text, encoding="utf-8")
        created += 1
    log(st, f"Review Department docs initialised ({created} created, {preserved} preserved).")
    save(proj, st)
    print(f"Review Department at {rd_dir}: {created} created, {preserved} preserved.")


def cmd_review_check(a):
    """Verify the 10 persistent Review Department files (and 15-point QC checklist under --strict)."""
    proj = Path(a.dir); st = load(proj)
    rd_dir = proj / "reports" / "review_dept"
    missing = [name for name in REVIEW_DEPT_FILES if not (rd_dir / name).exists()]
    if missing:
        print(f"REVIEW DEPT INCOMPLETE ({len(REVIEW_DEPT_FILES) - len(missing)}/{len(REVIEW_DEPT_FILES)} files):")
        for m in missing:
            print(f"  MISSING: reports/review_dept/{m}")
        sys.exit(2)
    guide = (rd_dir / "review_department_guidelines.md").read_text(encoding="utf-8")
    checked = len(re.findall(r"^- \[[xX]\] ", guide, re.M))
    unchecked = len(re.findall(r"^- \[ \] ", guide, re.M))
    draft_reports = []
    for rep in ("whole_book_evaluation.md", "publication_readiness_report.md"):
        txt = (rd_dir / rep).read_text(encoding="utf-8")
        head = txt.split("---")[1] if txt.count("---") >= 2 else txt[:500]
        m = re.search(r"^status:\s*([A-Za-z_-]+)", head, re.M)
        if not m or m.group(1).upper() == "DRAFT":
            draft_reports.append(rep)
    print(f"REVIEW DEPT: {st['title']} | files: {len(REVIEW_DEPT_FILES)}/{len(REVIEW_DEPT_FILES)} | "
          f"QC checklist: {checked}/{checked + unchecked} complete")
    bad = False
    if a.strict:
        if unchecked or checked < 15:
            bad = True
            print(f"  STRICT: 15-point QC checklist incomplete ({checked} checked, {unchecked} remaining).")
        if draft_reports:
            bad = True
            print(f"  STRICT: report(s) still DRAFT: {', '.join(draft_reports)}")
    sys.exit(2 if bad else 0)


def cmd_lint(a):
    proj = Path(a.dir); st = load(proj)
    issues, notes = [], []
    for f in REQUIRED_FILES:
        if not (proj / f).exists():
            issues.append(f"Missing required file: {f}")
    approved = sorted(int(k) for k, v in st["chapters"].items() if v["status"] == "approved")
    last = max(approved) if approved else 0

    led = proj / "continuity_ledger.md"
    ids = set()
    if led.exists():
        for i, line in enumerate(led.read_text(encoding="utf-8").splitlines(), 1):
            if line.startswith("- ["):
                m = LEDGER_RE.match(line)
                if not m:
                    issues.append(f"continuity_ledger.md:{i} malformed entry (see template format)")
                    continue
                if m["id"] in ids:
                    issues.append(f"continuity_ledger.md:{i} duplicate id {m['id']}")
                ids.add(m["id"])
                if int(m["ch"]) > last and last != 0 and st["phase"] == "writing":
                    notes.append(f"ledger {m['id']} refers to ch {m['ch']} (not yet approved: fine if planned canon)")

    thr = proj / "unresolved_plot_threads.md"
    open_threads = []
    if thr.exists():
        seen = set()
        for i, line in enumerate(thr.read_text(encoding="utf-8").splitlines(), 1):
            if line.startswith("- T"):
                m = THREAD_RE.match(line)
                if not m:
                    issues.append(f"unresolved_plot_threads.md:{i} malformed entry")
                    continue
                if m["id"] in seen:
                    issues.append(f"unresolved_plot_threads.md:{i} duplicate id {m['id']}")
                seen.add(m["id"])
                if m["status"] not in THREAD_STATUSES:
                    issues.append(f"{m['id']}: invalid status '{m['status']}'")
                if m["status"] in ("open", "carried"):
                    open_threads.append(m)
                    due = m["due"]
                    if due.startswith("ch") and int(due[2:]) <= last:
                        issues.append(f"{m['id']} is OVERDUE (due {due}, approved through ch {last}): "
                                      "resolve it, re-plan it with Orchestrator approval, or mark "
                                      "dropped-intentional with a reason.")
                    if due == "none":
                        issues.append(f"{m['id']} has no due chapter; every open thread needs a plan.")
                if m["status"] == "resolved" and not m["res"]:
                    issues.append(f"{m['id']} marked resolved without a resolution chapter.")
    if st["phase"] in ("final_review", "complete") and open_threads:
        for m in open_threads:
            if m["due"] not in ("series",):
                issues.append(f"{m['id']} still open at final review (due {m['due']}).")

    summ = (proj / "chapter_summaries.md").read_text(encoding="utf-8") if (proj / "chapter_summaries.md").exists() else ""
    for n in approved:
        if not re.search(rf"^##\s+Chapter\s+0*{n}\b", summ, re.M):
            issues.append(f"Approved chapter {n} has no entry in chapter_summaries.md")

    sb_path = proj / "adaptive_writing_style_bible.md"
    if sb_path.exists() or st.get("style_system_version", 0) >= 1:
        sb = inspect_style_bible(proj)
        if not sb["exists"]:
            issues.append("Missing required file: adaptive_writing_style_bible.md")
        else:
            for sec in sb["missing_sections"]:
                issues.append(f"adaptive_writing_style_bible.md missing required section: ## {sec}")
            if st["phase"] in ("planning", "writing", "final_review", "complete") and sb["empty_sections"]:
                notes.append(f"adaptive_writing_style_bible.md has {len(sb['empty_sections'])} unpopulated section(s)")

    print(f"Approved chapters: {approved or 'none'} | open threads: {len(open_threads)}")
    for n in notes: print("note:", n)
    if issues:
        print("LINT ISSUES:"); [print(" -", x) for x in issues]; sys.exit(2)
    print("Lint OK.")


def cmd_status(a):
    proj = Path(a.dir); st = load(proj)
    print(f"{st['title']} | {st['category']} | {st['genre'] or 'genre TBD'} | phase: {st['phase']}")
    print("User/editor gates:", ", ".join(f"{g}✓" for g in st["approvals"]) or "none yet")
    print(f"Authorship mode: {st.get('authorship_mode', '-')} | publication intent: {st.get('publication_intent', '-')}"
          + (f" | editorial stage: {st['final_stage']}" if st.get("final_stage") else ""))
    tot = st["total_chapters"]
    ap = [k for k, v in st["chapters"].items() if v["status"] == "approved"]
    wc = sum(approved_words(proj, v) for v in st["chapters"].values() if v["status"] == "approved")
    tw = st.get("target_words") or 0
    prog = ""
    if tw and tot:
        exp = tw * len(ap) / tot
        prog = f" | target {tw} (pace: {wc / exp:.0%} of plan so far)" if ap and exp else f" | target {tw}"
    print(f"Chapters: {len(ap)}/{tot} approved | {wc} approved words{prog}")
    for k in sorted(st["chapters"], key=int):
        v = st["chapters"][k]
        eff = v["cycle"] - v.get("base_cycle", 0)
        extra = f" cycle {eff}" if eff else (f" (reopened x{1 + 0})" if v.get("base_cycle") else "")
        g = f" gate={v['gate']['verdict']}" if v.get("gate") else ""
        print(f"  ch {pad(k)}: {v['status']}{extra}{g}")


def cmd_resume(a):
    """Recover project state after a break. Prints the briefing the Orchestrator must act on."""
    proj = Path(a.dir); st = load(proj)
    print("=== RESUME BRIEFING ===")
    cmd_status(a)
    print("\nIntegrity check:")
    try:
        cmd_verify(a)
    except SystemExit:
        print("  (fix integrity problems before continuing)")
    nxt = None
    for k in sorted(st["chapters"], key=int):
        if st["chapters"][k]["status"] != "approved":
            nxt = int(k); break
    if st.get("final_stage") and st["phase"] == "final_review":
        print(f"\nEditorial stage in progress: {st['final_stage']} (developmental -> line -> copyedit -> proofread -> signoff)")
    print("\nOrchestrator: read in this order before acting:")
    print("  1. project_progress.md  2. story_bible.md  3. writing_style_guide.md")
    if (proj / "adaptive_writing_style_bible.md").exists():
        print("     + adaptive_writing_style_bible.md")
    print("  4. unresolved_plot_threads.md  5. continuity_ledger.md  6. chapter_summaries.md")
    if nxt:
        prev = f"chapters/ch_{pad(nxt-1)}_approved.md" if nxt > 1 else "(none: this is chapter 1)"
        print(f"  7. previous approved chapter in full: {prev}")
        print(f"\nNEXT ACTION: chapter {nxt} is '{st['chapters'][str(nxt)]['status']}'.")
    elif st["phase"] == "writing":
        print("\nNEXT ACTION: all planned chapters approved -> set phase final_review.")
    print("\nRecent log:"); [print("  ", l) for l in st["log"][-6:]]
    print("\nTell the user in 3-5 lines where the book stands, then continue. Do not re-ask "
          "anything already answered in project_brief.md.")


def approved_words(proj: Path, v: dict) -> int:
    """Recomputed from the locked file (process comments are not words)."""
    p = proj / v["approved"] if v.get("approved") else None
    return words(p.read_text(encoding="utf-8")) if p and p.exists() else v.get("approved_words", 0)


def cmd_wordcount(a):
    proj = Path(a.dir); st = load(proj)
    total = 0
    for k in sorted(st["chapters"], key=int):
        v = st["chapters"][k]
        w = approved_words(proj, v) if v["status"] == "approved" else (v.get("draft_words") or 0)
        total += w if v["status"] == "approved" else 0
        print(f"ch {pad(k)} [{v['status']}] {w} words")
    print(f"Approved total: {total}")
    tw = st.get("target_words") or 0
    if tw and st["total_chapters"]:
        done = sum(1 for v in st["chapters"].values() if v["status"] == "approved")
        if done:
            proj_total = total / done * st["total_chapters"]
            drift = (proj_total - tw) / tw
            print(f"Target {tw} | projected at current chapter length {proj_total:.0f} ({drift:+.0%})"
                  + ("  <- outside the +/-10% band: adjust the plan or the target" if abs(drift) > 0.10 else ""))


def cmd_export(a):
    proj = Path(a.dir); st = load(proj)
    compile_manuscript(proj, st)
    ms = proj / "manuscript.md"
    st["export"] = {"format": a.format, "sha": sha(ms), "stage": st.get("final_stage"), "at": now()}
    save(proj, st)
    if a.format == "md":
        print(f"Manuscript: {ms}"); return
    try:
        from docx import Document
        from docx.shared import Pt
    except ImportError:
        die("python-docx not installed (pip install python-docx --break-system-packages), "
            "or use the docx skill on manuscript.md.")
    doc = Document()
    doc.styles["Normal"].font.name = "Georgia"; doc.styles["Normal"].font.size = Pt(11.5)
    for block in ms.read_text(encoding="utf-8").split("\n"):
        line = block.rstrip()
        if line.startswith("# "):
            doc.add_heading(line[2:], 0 if not doc.paragraphs else 1)
        elif line.startswith("## "):
            doc.add_heading(line[3:], 2)
        elif line.strip() == "***" or line.strip() == "* * *":
            p = doc.add_paragraph("* * *"); p.alignment = 1
        elif line.strip():
            doc.add_paragraph(line)
    out = proj / f"{re.sub(r'[^A-Za-z0-9]+', '_', st['title']).strip('_')}.docx"
    doc.save(out)
    print(f"Wrote {out}")


def cmd_pack(a):
    proj = Path(a.dir); load(proj)
    out = Path(a.out) if a.out else proj.with_suffix(".zip")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in proj.rglob("*"):
            if p.is_file() and not p.name.startswith(".") and p != out:
                z.write(p, p.relative_to(proj.parent))
    print(f"Packed project -> {out}\nGive this to the user; to resume, they upload it and you run `resume`.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def add(name, fn, *args, **opts):
        p = sub.add_parser(name, help=opts.get("help"))
        p.add_argument("dir")
        for arg in args:
            p.add_argument(*arg[0], **arg[1])
        p.set_defaults(fn=fn)
        return p

    p = add("init", cmd_init, (["--title"], dict(required=True)),
            (["--category"], dict(choices=["fiction", "nonfiction"], required=True)),
            (["--genre"], dict(default="")),
            (["--authorship"], dict(choices=AUTHORSHIP_MODES, default="full_draft")),
            (["--publication"], dict(choices=PUBLICATION_INTENTS, default="undecided")),
            help="Create a project folder from templates")
    add("status", cmd_status, help="Show phase, gates and chapter table")
    add("resume", cmd_resume, help="Recovery briefing after a break")
    add("set-phase", cmd_set_phase, (["phase"], {}), help="Advance the phase (checks prerequisites)")
    add("approve-gate", cmd_approve_gate, (["gate"], {}), (["--by-user"], dict(action="store_true")),
        (["--note"], dict(default="")), help="Record brief/story_bible/outline/final approvals")
    add("plan-chapters", cmd_plan_chapters, (["count"], dict(type=int)),
        (["--target-words"], dict(type=int, default=0)), help="Register N chapters (+ optional total word target)")
    add("begin", cmd_begin, (["chapter"], {}), help="Start a chapter (previous must be approved)")
    add("submit", cmd_submit, (["chapter"], {}), (["--file"], dict(required=True)),
        (["--by"], dict(choices=["ai", "user", "mixed"], default="")),
        help="Register a draft/revision for review (--by records who wrote it, for the provenance log)")
    add("gate", cmd_gate, (["chapter"], {}), (["scorecard"], {}),
        help="Mechanically evaluate a scorecard JSON (exit 0 only if PASS_ELIGIBLE)")
    add("approve", cmd_approve, (["chapter"], {}), (["--ack-warnings"], dict(default="")),
        help="Orchestrator approval: lock chapter + rebuild manuscript (gate warnings must be acknowledged)")
    add("reopen", cmd_reopen, (["chapter"], {}), (["--reason"], dict(required=True)),
        (["--authorized-by"], dict(choices=["orchestrator", "user"])),
        (["--level"], dict(choices=["structural", "content", "copy"], default="content")),
        help="Documented reopening of a locked chapter (level decides how far back the editorial stage goes)")
    add("final-stage", cmd_final_stage, (["--report"], dict(required=True)),
        help="Complete the current editorial stage (developmental/line/copyedit/proofread) with its report")
    add("scan", cmd_scan, (["--file"], dict(default="")),
        help="Mechanical proofreading + AI-tell/repetition census (manuscript by default; recorded)")
    add("verify", cmd_verify, help="Hash-check approved chapters and manuscript")
    add("lint", cmd_lint, help="Check required files, ledger, threads, summaries")
    add("style-check", cmd_style_check, (["--strict"], dict(action="store_true")),
        help="Verify adaptive_writing_style_bible.md has all 20 required sections (and is populated/approved with --strict)")
    add("review-init", cmd_review_init, (["--force"], dict(action="store_true")),
        help="Create the 10 persistent Multi-Agent Review Department files under reports/review_dept/")
    add("review-check", cmd_review_check, (["--strict"], dict(action="store_true")),
        help="Verify all 10 Review Department files exist (and 15-point QC + final reports complete under --strict)")
    add("wordcount", cmd_wordcount, help="Word counts per chapter")
    add("export", cmd_export, (["--format"], dict(choices=["md", "docx"], default="md")),
        help="Compile manuscript (md) or write a .docx")
    add("pack", cmd_pack, (["--out"], dict(default="")), help="Zip the project so it survives between sessions")

    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()

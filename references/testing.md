# Testing the System

Two layers: **mechanical tests** (automated, deterministic) and **editorial scenario
tests** (the agents' judgment, run by following the skill). Be clear about which is which.

## Contents
1. Mechanical tests · 2. Scenarios A–G: expected behaviour, how to run, observed result
3. What was NOT tested / known limitations · 4. How to re-test after editing the skill
5. Regression log

## 1. Mechanical tests
`python tests/test_bookctl.py -v` (61 tests, ~40–200 s depending on platform). Covers: scaffolding of all 15
files + working records (`adaptive_writing_style_bible.md`, `provenance_log.md`, `style_sheet.md`, and `review-init`/`review-check` for the 10 Review Department files); phase ordering and gate prerequisites; user gates need `--by-user`; chapters in
order; approval impossible without a passing gate on the *current* draft hash; critical
failures blocking despite high scores; thresholds (≤4 hard block, ≥6 floor, ≥7 critical
dimensions, mean 7.5); invalid/rationale-free scorecards; N/A misuse; uniform-score
warning and mandatory acknowledgement; 3-cycle escalation; process omissions not wasting a
cycle (`INCOMPLETE_REVIEW`); non-fiction fact floor; tamper detection on approved text;
reopen rules, draft-history preservation and archive of superseded text; overdue/dropped
thread, duplicate-ID and missing-summary lint; pack → unzip → resume; export; the Deep
Reader's rules (a technically perfect but empty chapter is blocked on `depth_and_resonance`;
the `deep_reader` review is required; the dimension cannot be N/A; projects created before
the agent existed keep the original rubric).

## 2. Scenarios

Run each by giving the skill the stated input. A and B were exercised on their own
inputs (outputs in `tests/`); C-G were executed end-to-end on the demo project `examples/salt-ledger/` (a six-chapter
literary-mystery novella; chapters 1–3 written, so scenarios were exercised on short
text). The agents were played by one model following the files (Mode A), so this tests the
*process*, not independent reviewers.

**A. User gives only a basic idea.** Saved output: `tests/scenario_A_basic_idea.md`.
*Expected:* extracts genre/setting/theme without asking; ≤5 Tier-1 questions, each with a
suggested default; offers creative freedom explicitly; no writing before approval.
*Observed:* the Inquiry Agent output meets each check (see file). The user's replies are
simulated by the test author. ✔

**B. User provides complete characters and outline.** Saved output:
`tests/scenario_B_full_material.md`. *Expected:* nothing replaced; supplied material goes
in USER-LOCKED CANON verbatim; the Architect/Planner raise weaknesses as questions or
proposals. *Observed:* met in that run (the Architect asks about a too-quick reversal
rather than editing it; a would-be `character_betrayal` is recorded as a constraint).
In the demo project the same principle appeared when the Orchestrator ruled against the
Architect's wish to make Ilan an antagonist (it conflicted with the supplied character). ✔

**C. Writer contradicts an earlier chapter.** *Observed (chapter 2 v1):* Mara used a key she
had handed to her brother in chapter 1, and phoned from the kitchen where the bible's Hard
Rule 2 allows no signal. The Continuity report quoted both sides (ledger F003 + ch1
passage), classified both as Critical, and returned `BLOCK`; the gate returned
`BLOCKED_CRITICAL` despite engagement 8/pacing 8/genre 8; the Orchestrator merged
the continuity issue with the Reviewer's "purpose lost" issue as one root cause, issued a
scoped Revision Order; the revision passed the targeted re-check. ✔ (Note: the rule-2
violation was not planted deliberately; the draft happened to contain it and was caught.)

**D. Grammatically correct but emotionally weak chapter.** *Observed (chapter 3 v1):* clean
mechanics (language 8) but the letters were summarised and emotion labelled. The Reviewer
identified it as "a report, not a scene", gave craft-level fixes (render, withhold, cost),
scored emotion 4; the gate blocked on that single dimension; v2 passed. ✔ Mechanism proven.
Limitation: a model scoring its own text will not always catch this; see §3.

**E. Unresolved plot thread.** *Observed:* thread T003 was due in chapter 3; v1 ignored it,
Continuity flagged it (CONT-03-1); after approval `bookctl lint` failed with "T003 is
OVERDUE" until the thread file was updated. Also tested: threads with no due chapter,
resolved-without-resolution, duplicates. ✔

**F. User changes an important character mid-book.** *Observed:* request "Ilan is Mara's
half-brother". The Orchestrator froze writing, the Continuity Agent produced an Impact
Analysis (affected chapters, ledger, outline, new thread, risk, 3 options with a
recommendation), the user chose an option, the decision was logged, chapter 1 was reopened
with `--authorized-by user`, revised, re-checked, re-approved; chapters 2–3 were
re-verified against the new canon and found unaffected; superseded text is archived. ✔

**G. Resume after a long break.** *Observed:* `pack` → unzip into a clean directory →
`resume` printed phase, gates, chapter table, integrity result, the reading order and
"NEXT ACTION: chapter 4"; no re-interview. ✔ Hash verification passes; tampering is
detected (unit test).

**H. Technically correct but emotionally empty, shallow or psychologically false (Deep
Reader).** Run retroactively on the demo chapters (artifacts in
`examples/salt-ledger/run-artifacts/reports/*deep_reader*`; the demo run itself predates
Agent 14). *Expected:* flags emptiness the craft checks miss, with located, evidenced issues
and fix *directions*; does not demand philosophy or feeling where restraint is the point;
does not invent symbolism; preserves intentional ambiguity; does not alter the author's
message; the gate blocks on `depth_and_resonance`. *Observed:* on chapter 3 draft 1 it
scored depth 4 and identified three Major issues the Reviewer had not framed this way: the
reaction was psychologically too tidy for being left on purpose, Mara's defining defence
(cataloguing) vanished, and reading every letter contradicted the book's *sealed things*
theme. On chapter 1 it explicitly declined to ask for more feeling ("restraint is the
emotion") and marked philosophy n/a. On the approved chapter 3 text it found one new Minor
inconsistency (the last line "the first thing she had ever kept from him" conflicts with her
earlier withholding of the ledger), which the Orchestrator logged for the Phase-5 polish
list rather than reopening. ✔ Caveat: this was one model reading its own demo chapters;
the finding is useful evidence, not proof of independent depth judgment.

**I. Publication-readiness pipeline (audit additions).** Mechanical, covered by tests:
the professional editorial sequence cannot be skipped; the proofread stage needs a fresh export
made in that stage plus a clean `scan`; the final sign-off needs the Final Editor *and* the user (`--by-user`);
reopening after sign-off withdraws sign-offs and returns the book to the right stage by `--level`.
Also covered: review reports must exist as files with the envelope; a blocking report cannot be ignored;
process comments never reach `manuscript.md` or word counts; provenance is logged on approval;
target-length pace is reported. *Not* tested: any real human review, a real KDP/agent submission,
or the quality of the publishing-package templates on a live book.

## 3. What was NOT tested / known limitations (read this)

- **No independent reviewers.** In sequential mode one model plays writer and critic. The
  safeguards (role isolation, evidence-based checks, a programmatic gate, user gates)
  reduce but do not remove shared blind spots. For high-stakes books use sub-agents
  (Mode B) and keep the user's chapter checkpoints.
- **Only chapters 1–3 of a six-chapter novella were written.** The system has not been run
  through a 30-chapter novel. Context-loading and ledger-splitting rules (memory-structure
  §3) are designed for length but untested at that scale.
- **No benchmark against a baseline.** I did not run a blind with-skill vs no-skill
  comparison of prose quality. Quality claims rest on the process checks above, not on a
  measured improvement.
- **Scores are noisy.** That is why critical failures, thresholds and written rationales
  matter more than averages, and why the gate refuses empty reasoning. The warnings and
  `--ack-warnings` exist because a uniform-score scorecard happened in the demo run.
- **Fact-checking depends on tools.** Without web search the Fact-Checker can only flag
  and mark `PLAUSIBLE-UNVERIFIED`; it will not invent verification.
- **Taste is the user's.** The system enforces coherence, continuity and craft standards;
  it cannot guarantee the book is to a given reader's taste or commercially successful.
- The Deep Reader's whole-book pass and the foundation review mode have not been exercised
  (the demo has only three chapters).
- Not tested: docx export formatting quality (basic export only); the optional specialist
  modules S1–S5 on real manuscripts; non-English books.

## 4. Re-testing after you edit the skill
1. `python tests/test_bookctl.py` must pass.
2. Re-run Scenarios A–G using `examples/salt-ledger/` as the baseline project (the
   `drafts/` and `reports/` folders show what correct artifacts look like).
3. Add a regression entry below for any failure found.

## 5. Regression log (problems found while testing, and fixes)
| # | Found | Fix |
|---|---|---|
| 1 | A scorecard failing only for process omissions (e.g. missing re-check flag) moved the chapter to "revision", forcing a pointless new draft | New verdict `INCOMPLETE_REVIEW`: chapter stays in review on the same draft; no cycle consumed |
| 2 | The uniform-score warning was printed but `approve` ran anyway | `approve` now refuses until warnings are acknowledged with a logged reason (≥8 words) |
| 3 | Reopening a chapter reset its cycle counter and overwrote its earlier draft file | Absolute draft numbering; per-reopen 3-cycle budget (`base_cycle`); superseded approved text archived |
| 4 | Manuscript verification rebuilt the file as a side effect | `verify` now only compares; `export` rebuilds |
| 5 | Depth (emotional, psychological, thematic) had no owner or gate: the system could approve a correct but hollow chapter on craft scores alone | Added Agent 14 (Deep Reader), the `depth_and_resonance` dimension, and the required `deep_reader` review; old projects keep rubric v1 via `rubric_version` |
| 6 | `approve-gate final_user` did not need `--by-user`, and `complete` did not require the user's final confirmation | Both enforced; `final_user` needs the Final Editor sign-off first |
| 7 | `final_review` could be entered with unapproved chapters; sign-offs survived a later reopen | Entry requires all chapters approved; reopen withdraws sign-offs and resets the editorial stage by level |
| 8 | A scorecard for the wrong chapter was accepted | `gate` refuses a mismatched `chapter` |
| 9 | `reviews_completed` was self-declared: a review could be claimed but never run, or a BLOCK report ignored | Rubric v2 requires the report files (envelope + current-cycle re-checks) and records any BLOCK |
| 10 | Writer's process comments (pre-write checklists) leaked into `manuscript.md` and inflated word counts (found by running the new `scan` on the demo) | Comments stripped from the compiled manuscript and from counts; `scan` errors if any remain; demo manuscript rebuilt |
| 11 | No professional editing sequence or mechanical proofreading; a single "language" pass | Phase-5 stages (developmental, line, copyedit, proofread, signoff), `style_sheet.md`, `scan` |
| 12 | No handling of AI-disclosure/copyright, authorship, human review, publication route, length norms or comps (gaps found by the research) | New references, authorship modes, provenance log, publishing templates, Inquiry questions |

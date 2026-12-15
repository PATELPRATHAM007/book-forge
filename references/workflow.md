# Workflow & Approval Logic

## Contents
1. Phase map and gates
2. Phase 1 Discovery · 3. Phase 2 Foundation · 4. Phase 3 Planning
5. Phase 4 Chapter loop (14 steps) · 6. Review cycles and exit criteria
7. Phase 5 Final review · 8. Autonomy modes and session pacing
9. Resume after a break · 10. Mid-book change control · 11. Error handling

## 1. Phase map and gates

```
discovery ──[G1 user: brief]──► foundation ──[G2 user: story_bible]──► planning
   ──[G3 user: outline]──► writing (chapter loop ×N) ──► final_review
   ──[G4 Final Editor: PUBLICATION-READY]──[G5 user: confirm]──► complete
```
`bookctl set-phase` refuses to skip phases or enter one without its approvals.
User gates require `approve-gate <gate> --by-user`, which the Orchestrator runs **only
after the user said yes in the conversation**.

## 2. Phase 1: Project Discovery
1. User gives an idea (any size). Orchestrator runs `bookctl init`.
2. Inquiry Agent extracts → classifies fields (specified / delegated / silent) → asks only
   what is missing → proposes options where the user delegated.
3. Orchestrator reviews the brief for contradictions (e.g. "children's book" + "graphic
   horror"), resolves them with the user, and presents a ≤15-line summary.
4. Before G1 the Inquiry Agent also settles, briefly and once: **authorship mode** (full_draft / co_write /
   editor_only), **publication intent** (personal / self-publish / traditional / undecided) with the
   **AI-disclosure and human-authorship notes** (`ai-authorship-and-rights.md` §1, ~5 lines), a **length
   sanity check** against genre norms (`market-and-length.md`), 3-5 **comp titles**, series or standalone,
   and the **human review plan** (beta readers, specialist/sensitivity readers, professional edit).
5. **G1:** user approves the brief. Autonomy mode recorded.

## 3. Phase 2: Story Foundation
1. Parallel-minded (sequential in practice): Genre Research → Story Architect →
   Character → World-Building, each reading the earlier outputs, with Architect,
   Character and World cross-checking each other (e.g. an arc needs a world rule).
2. **Adaptive Style Architecture (only after Step 1 establishes what the book is):** Agent 15
   (`agents/15-adaptive-style-architect.md`) analyzes the 16 book-identity factors and creates
   the 20-section `adaptive_writing_style_bible.md` (with character voice profiles in §14
   and scene adaptation rules in §17), aligning `writing_style_guide.md`. Optional: Deep Reader
   foundation review of planned emotional arcs, theme, and psychological plausibility; S5
   Originality screen; a sample paragraph for the user to approve.
3. Orchestrator reads all foundation reports (including `style_architect_c1.md`), lists
   conflicts, rules on each (`DECISION`), and compiles `story_bible.md`. User-locked canon
   and creative preferences are preserved verbatim.
4. **G2:** present the Story Bible and Dynamic Writing Style Bible summary + "decisions I
   made for you". User approves before any manuscript prose is written (sample paragraphs
   excepted).

Continuous capability: across Phases 1–5, whenever any specialist lacks domain, historical,
cultural, or technical knowledge, the Orchestrator triggers targeted research (Genre Research
/ Fact-Checker), validates findings, and delivers practical instructions to the specialists.

## 4. Phase 3: Book Planning
1. Planner (with Architect) writes `chapter_outline.md`; Continuity Agent seeds
   `unresolved_plot_threads.md` and the first ledger entries (canon facts from the bible).
2. Orchestrator tests the plan: change-per-chapter, thread payoffs, arc pressure
   points, pacing curve, reveal plants, ending set-ups, word budget.
3. `bookctl plan-chapters N`.
4. **G3:** user approves the outline (or the first act in detail + the rest in summary
   for very long books, with the rest re-confirmed at act boundaries).

## 5. Phase 4: Chapter loop (the exact 14 steps)

For chapter *n* (chapters are written strictly in order; `bookctl begin` enforces that
chapter n-1 is approved).

| # | Who | Action | Output / command |
|---|---|---|---|
| 1 | Orchestrator | Select chapter, write Chapter Brief with objectives, threads, canon touched, pitfalls | `reports/ch_NN/brief.md`, `bookctl begin n` |
| 2 | Orchestrator → Writer | Hand over brief, story bible, `adaptive_writing_style_bible.md`, previous chapter, ledger, relevant future plot | Pre-Write Checklist logged |
| 3 | Writer | Plan scene-level adaptation (10 scene questions), write the chapter + Post-Write Package | `chapters/ch_NN_draft.md`, Writer's Note, proposed continuity updates |
| 4 | Reviewer | Independent blind-first review (including style compliance: genre prose, voice, character dialogue, pacing, description, techniques, book unity) | `reviewer_c1.md` |
| 4b | Deep Reader | Independent cold read for emotional truth, psychology, theme, subtext & style-experience fit (emotion expression, natural philosophy, voice evolution); scores `depth_and_resonance` | `deep_reader_c1.md`, `theme_tracker.md` |
| 5 | Continuity | Check against ledger, threads, previous chapter, upcoming outline | `continuity_c1.md` |
| 6 | Language Editor | Grammar, clarity, voice-preserving edits | `language_c1.md` |
| 7 | Fact-Checker | Verify real-world claims (skip with a logged reason if none) | `fact_c1.md` |
| 8 | Each agent | Deliver structured reports | saved to `reports/ch_NN/` |
| 9 | Orchestrator | Read draft + reports, reject vague ones, merge, resolve conflicts, sequence, write the Consolidated Revision Plan | `revision_plan_c1.md` (+ `DECISION`s) |
| 10 | Orchestrator → Writer | Specific instructions, scope-limited | REVISION_ORDER |
| 11 | Writer | Revise only what's listed; deliver change log | `bookctl submit n --file ...` (cycle++) |
| 12 | Reviewer + Continuity (+ Deep Reader if the fix touched emotion, motive, theme or arcs) | Re-check the revised version (targeted if the fix was small, full if events/canon changed) | `reviewer_c2.md`, `continuity_c2.md`, `deep_reader_c2.md` |
| 13 | Orchestrator | Build scorecard → `bookctl gate n scorecard.json`; read result; approve or loop | `bookctl approve n` or back to 9 |
| 14 | Writer + Continuity (+ Style Architect on shifts) | Save approved chapter's summary, ledger entries, thread updates; Orchestrator updates progress; if arcs/stakes/tone shifted, Agent 15 proposes adaptive style update (major identity shifts require Orchestrator approval) | `bookctl lint`, `bookctl verify` |

Steps 4–7 (including 4b) are independent: on platforms with sub-agents run them in parallel with their
declared inputs only. On a single model run them sequentially with the role-isolation
rules.

**First-cycle shortcut:** if reports 4–7 all return PASS with no Major/Critical issues and
the Orchestrator agrees after reading the draft, steps 9–12 may be skipped and the
scorecard built directly. Polish notes can be applied by the Writer as a micro-edit.
(Rule 11: don't repeat the full process for a small correction.)

## 6. Review cycles and exit criteria
- Maximum **3 cycles** per chapter; the gate returns `ESCALATE` at the 3rd failure.
  Escalation means: find the structural cause (brief, outline, canon, Writer
  misunderstanding), fix upstream, restart the chapter's cycle count only with the
  Orchestrator's written decision, or take the question to the user.
- **Approval minimums** (enforced by `bookctl gate`; see `quality-rubric.md`): all
  reviews done (Reviewer, Continuity, Language Editor, **Deep Reader**, plus Fact-Checker where relevant); no open critical failure; no score ≤4; every dimension ≥6 (including `depth_and_resonance`); story
  coherence, continuity and character consistency ≥7; mean ≥7.5; non-fiction factual
  accuracy ≥8; ≥12-word rationale per score; Orchestrator notes with real reasoning;
  revised drafts re-checked.
- **Critical failure conditions** block regardless of the mean: continuity break, plot
  logic break, character betrayal without motivation, world-rule violation, unapproved
  canon override, POV/tense break, user-constraint violation, unsupported/fabricated
  fact or source, dropped thread, unapproved outline deviation, modification of an
  approved chapter.

## 7. Phase 5: Final Review
Entering the phase (`set-phase final_review`) requires **every planned chapter approved** and starts
the **professional editorial sequence**, enforced by `bookctl final-stage`. Each stage assumes the
previous is finished (the published order for good reason: don't polish sentences a structural
edit will delete). Each stage ends with a saved report and `final-stage --report <file>`.

| Stage | Who / what | Output | Changes during the stage |
|---|---|---|---|
| **1 developmental** | Final Manuscript Editor (structure, arcs, pacing, ending, thread closure) + Deep Reader whole-book pass (theme payoff, emotional shape, what the reader is left with); optional S2/S3/S5 | `reports/final/final_editor_c1.md`, `deep_reader_book.md` | Structural/content fixes via `reopen --level structural\|content`, the normal chapter loop, re-approval |
| **2 line** | Copy Editor in *line-edit mode* across the whole manuscript (voice, rhythm, clarity, tics census from `scan`) | `reports/final/line_edit.md` | Accepted edits via reopen `--level content` |
| **3 copyedit** | Copy Editor in *copyedit mode* with `style_sheet.md` (spelling, names, hyphenation, numbers, timeline, consistency); Fact-Checker's remaining flags | `reports/final/copyedit.md`, updated style sheet | Edits via reopen `--level copy` |
| **4 proofread** | Copy Editor in *proofread mode*, fresh eyes, on a **fresh export made during this stage** (`export`), plus a clean `scan` (error-level findings cleared). Advise a human proofread for anything sold | `reports/final/proofread.md` | Typo fixes via reopen `--level copy`, then re-export and re-scan |
| **5 signoff** | Final Manuscript Editor's `PUBLICATION-READY` verdict, then the user's final confirmation | `approve-gate final_editor`, `approve-gate final_user --by-user` | none |

Reopen levels send the book back only as far as needed: `structural` → stage 1; `content` → stage 2 (if
later); `copy` → stays (from signoff/complete: back to proofread with sign-offs withdrawn and export/scan
invalidated). `set-phase complete` requires both sign-offs and stage `signoff`.
After each stage: `bookctl verify` and `lint`. Before stage 4: `export`, `scan`.
**Human review checkpoint (recommended, plan it in Phase 1):** beta readers (see
`templates/publishing/beta_reader_kit.md`) after stage 1 or 2; specialist/sensitivity readers as the
brief decided; a human proofread before sale. Log human feedback in `reviewer_feedback.md` as `source: human-*`
and run it through the revision loop. Weight patterns (3+ readers), not single opinions.
**Then:** optional S4 Publishing Package (metadata, blurb, front/back matter, query/proposal, AI-use
statement from `provenance_log.md`), S5 Originality/permissions, `export --format docx`, `pack`.
**Full Review Department Audit (`references/review-department.md`):** During Phase 5 (or on a
standalone complete-manuscript evaluation request), run `bookctl review-init <dir>` to create
the 10 persistent review files in `reports/review_dept/`, dispatch all 8 review specialists
(Agents 9, 11, 13, 14, 17–20) independently on the same locked manuscript version, log
conflicts and prioritized tasks, complete Report A + Report B and the 15-point QC checklist,
and verify with `bookctl review-check <dir>`.

## 8. Autonomy modes and session pacing
- `every_chapter`: show the user the Chapter Dashboard and wait for a "continue/adjust".
- `every_5_chapters`: continue through approved chapters; pause at 5-chapter marks and at
  any escalation.
- `milestones_only`: pause at act boundaries, escalations, and the end.
In every mode the three user gates are mandatory and any change to locked canon needs
approval.

**Reality of length.** A full book is far larger than one conversation can hold. Work in
sessions of a few chapters; each session ends with: summary/ledger/threads updated,
`project_progress.md` current, `bookctl lint` + `verify` clean, `bookctl pack`, and a
message telling the user how to resume. Long chapters are written in scene-sized pieces
if needed; the chapter is still reviewed as one unit.

## 9. Resume after a break (Scenario G)
1. Unzip the user's project; `bookctl resume <dir>`.
2. Fix integrity/lint problems first.
3. Read, in order: `project_progress.md`, `story_bible.md`, `adaptive_writing_style_bible.md`
   (if present), `writing_style_guide.md`, `unresolved_plot_threads.md`, `continuity_ledger.md`,
   `chapter_summaries.md`, the last approved chapter in full.
4. State the recovered position to the user in 3–5 lines (phase, last approved chapter,
   next action, pending decisions). Do not re-interview them.
5. If a chapter was mid-review, resume at the step implied by `state.json` and the files
   in `reports/ch_NN/`: don't restart unless reports are missing or stale (draft hash
   mismatch).
6. If something looks inconsistent (a file is missing or edited by hand), trust
   `state.json` + approved chapter hashes, report the discrepancy, ask the user.

## 10. Mid-book change control (Scenario F)
See Orchestrator §H. Sequence: freeze → Continuity **Impact Analysis** → options to
user → approval → `DECISION` logged → update bible, profiles, outline, ledger, threads
→ `reopen` each affected approved chapter with reason and authorisation → revise in
order → Continuity re-verifies downstream chapters → resume the loop. Minor changes
(a name, an eye colour) go through the same record-keeping but need no user approval
unless they touch locked canon.

## 11. Error handling
| Situation | Response |
|---|---|
| Scorecard invalid (missing rationale, N/A misuse) | Fix and re-run `gate`; do not approve |
| Draft changed after the gate | Re-review; the gate checks the hash |
| `verify` reports modified approved text | Treat as `approved_chapter_modified`: restore from the zip/backup or `reopen` with reason |
| Agent report lacks `inputs_read` / locations | Reject and re-run that agent |
| Agents give contradictory advice | `DECISION` per precedence rules |
| User asks to "just write the whole book now" | Explain the gated process briefly, offer a faster autonomy mode, keep the gates |
| Context running low mid-chapter | Save the draft and reports, update progress, `pack`, tell the user how to resume |
| `INCOMPLETE_REVIEW`: "No report file for ..." | The review was claimed but not saved. Save `reports/ch_NN/<agent>_c<K>.md` (K = draft number) with the envelope, then re-run `gate` (no cycle used) |
| Gate: "raised a BLOCK/critical failure that the scorecard does not record" | A report blocked the chapter and the scorecard ignored it. Record it under `critical_failures` (resolve only after the re-check) |
| `scan` finds errors | Fix placeholders, comments, repeated words, mixed quotes, style-sheet violations; warnings are for judgment |
| Proofread stage refuses | It needs a fresh export from this stage, unchanged, plus a clean `scan` |
| A fix is needed after sign-off | `reopen --level copy\|content\|structural`; sign-offs are withdrawn and the book returns to the right stage |
| Tool unavailable (no web, no python) | Do the step manually with the same files; mark research as unverified; never skip the gate logic silently |

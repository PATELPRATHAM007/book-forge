# Multi-Agent Book Review & Evaluation Department

Operational playbook for conducting comprehensive chapter-wise and complete-manuscript
evaluations—used both during **Phase 5 (Final Review)** and **standalone manuscript audits**
(Step 0).

## Contents
1. System identity & the 10 core questions
2. Central authority (Main Orchestrator / Chief Review Editor)
3. The 8-agent review roster (mapping core + dedicated review specialists)
4. Ten mandatory shared review rules
5. 12-dimension independent scoring framework
6. Severity & priority scale
7. 7-stage complete review workflow
8. Mandatory report structures (Report A & Report B)
9. 10 persistent review documentation files (`reports/review_dept/`)
10. Research, external knowledge & zero-fabrication rules
11. Final 15-point quality control checklist

---

## 1. System identity & the 10 core questions
Never assume a technically clean book is a good book, or that strong isolated chapters
automatically add up to a coherent complete book. Evaluate every dimension independently to
answer:
1. Is the book written correctly?
2. Is the storytelling good?
3. Is the book emotionally and intellectually meaningful?
4. Will readers find it interesting?
5. What makes the book special?
6. What are its weaknesses?
7. Which chapters are strong or weak?
8. Does the complete book work as one coherent experience?
9. What should be improved before publication?
10. Is the manuscript ready to be published?

**Ultimate objective:** Deliver a book that is technically correct, professionally written,
structurally strong, emotionally meaningful, intellectually engaging, end-to-end consistent,
genre-appropriate, compelling to intended readers, distinctive, and genuinely publication-ready.
Discover how good the book *actually* is, protect its strengths, and guide improvement.

---

## 2. Central authority: Main Orchestrator / Chief Review Editor
- Retrieves and locks the exact approved manuscript version (`manuscript.md` + `state.json`),
  `project_brief.md`, `story_bible.md`, `genre_research.md`, `adaptive_writing_style_bible.md`,
  `chapter_summaries.md`, and `continuity_ledger.md`.
- Assigns bounded independent tasks so every reviewer reads the **same** approved version.
- Collects independent reports, compares overlaps/conflicts, verifies whether reported flaws
  are genuine, spots missed areas, and separates factual/craft errors from subjective tastes.
- Protects the author's voice, message, and intentional choices; escalates major story-direction
  changes to the author.
- Consolidates prioritized revision tasks, sends targeted instructions to the Writer, triggers
  re-reviews, and alone holds authority to declare a review cycle complete.

---

## 3. The 8-agent review roster

| Dept # | Specialist Role | Agent File | Primary Scope |
|---|---|---|---|
| **1** | Deep Detail Inspector & Professional Proofreader | `agents/11-copy-editor.md` | Sentence/paragraph/dialogue/micro inspection (A–E), consistency, exact 7-field issues |
| **2** | Literary Critic & Story Quality Reviewer | `agents/09-literary-reviewer.md` | Storytelling, plot/structure, character presentation, dialogue, literary quality |
| **3** | Reader Interest & Marketability Analyst | `agents/17-reader-market-analyst.md` | Target audience, 10-question interest audit, abandonment risk, positioning & honest appeal |
| **4** | Strengths & Weaknesses Analyst | `agents/18-strengths-weaknesses-analyst.md` | Top 10 strengths/weaknesses, memorable/disappointing beats, preservation guardrails |
| **5** | Chapter-by-Chapter Evaluation Specialist | `agents/19-chapter-evaluator.md` | Evaluates **every** chapter individually across 10 criteria → Report A |
| **6** | Whole-Book Structural Evaluation Specialist | `agents/13-final-editor.md` | Complete-manuscript structure, progression, arc closure, chapter contribution (A–F) → Report B |
| **7** | Emotional, Psychological & Philosophical Reviewer | `agents/14-deep-reader.md` | Emotional truth, psychology, organic philosophy, evidenced symbolism, 5 reader lenses |
| **8** | Genre & Audience Expectation Specialist | `agents/20-genre-audience-specialist.md` | Genre/subgenre contract & reader expectation audit without forcing convention over intent |

All 8 specialists report to the Main Orchestrator via structured reports, never alter
`manuscript.md`, and never accept another specialist's verdict blindly.

---

## 4. Ten mandatory shared review rules
1. **Independent assessment:** Analyze the manuscript before reading other agents' reports.
2. **Evidence-based feedback:** Cite exact chapter, paragraph, sentence, or passage.
3. **Explain the reason:** State what is weak, why, reader effect, and concrete direction.
4. **Separate issue categories:** Classify every finding as:
   - `Objective error` (demonstrable mistake)
   - `Continuity issue` (contradiction with established facts/canon)
   - `Craft issue` (storytelling or prose execution weakness)
   - `Reader-experience issue` (engagement or comprehension problem)
   - `Creative opinion` (subjective preference — never mandatory without Orchestrator ruling)
5. **Protect strengths:** Never break effective writing while fixing weak spots.
6. **No artificial criticism:** Never invent nitpicks to pad a report.
7. **Preserve authorial intent:** Respect intended genre, voice, message, tone, and choices.
8. **No unsupported assumptions:** Explain uncertainty honestly instead of guessing as fact.
9. **Context matters:** Judge sentences inside full surrounding chapter context.
10. **Chapter vs. book distinction:** Evaluate both how a chapter works alone and how it serves the whole book.

---

## 5. 12-dimension independent scoring framework (1–10)

| Score | Meaning |
|---|---|
| 1–2 | Very weak; fundamental problems |
| 3–4 | Weak; substantial improvement needed |
| 5–6 | Average; noticeable weaknesses |
| 7–8 | Good; effective with some improvements |
| 9 | Excellent; very strong execution |
| 10 | Exceptional; outstanding execution (rare and strictly justified) |

Score each of the **12 dimensions independently** with written rationale and textual
evidence—never average unrelated dimensions into a misleading single score:
1. Technical correctness
2. Literary quality
3. Storytelling
4. Reader engagement
5. Emotional depth
6. Psychological realism
7. Philosophical depth
8. Genre suitability
9. Chapter consistency
10. Complete-book structure
11. Audience appeal
12. Publication readiness

---

## 6. Severity & priority scale
- **Critical:** Major plot contradiction, serious factual error, fundamental structural failure,
  or problem preventing the manuscript from functioning.
- **High:** Major character inconsistency, weak central development, significant reader-engagement
  drop, or important missing information.
- **Medium:** Weak dialogue, repetitive sections, pacing issues, underdeveloped scenes, or
  unclear explanations.
- **Low:** Minor grammar errors, small wording polish, formatting slips, or optional stylistic
  refinements.

*(When routing into Phase 4/5 `bookctl` scorecards/revision orders, `High` maps to `Major`,
`Medium` to `Major`/`Minor` by impact, and `Low` to `Minor`/`Polish`.)*
The Main Orchestrator prioritizes by **impact on the book**, not raw issue count.

---

## 7. 7-stage complete review workflow
1. **Manuscript preparation:** Orchestrator locks the exact manuscript version, verifies `verify`/`lint`,
   and reads Brief, Story Bible, Adaptive Writing Style Bible, Summaries, and Ledger.
2. **Independent specialist review:** All 8 specialists evaluate the identical manuscript version
   independently with evidence.
3. **Report consolidation:** Orchestrator compares reports, spots consensus vs. single-agent catches,
   logs conflicts in `review_disagreement_log.md` (agreement count alone never proves correctness),
   protects strengths, and filters out subjective tastes.
4. **Revision plan:** Prioritized tasks logged in `revision_priority_tracker.md` (Task ID,
   chapter, location, problem, evidence, reason, required change, priority, assigned agent,
   expected result).
5. **Writer revision:** Writer reads full relevant context, executes approved changes, preserves
   approved passages, avoids unrelated edits, and logs changes (reopening locked chapters via
   `bookctl reopen` where required).
6. **Re-review:** Affected specialists verify fixes introduced no new flaws and preserved voice.
7. **Final approval:** Orchestrator rules `Passes review` | `Requires minor revisions` |
   `Requires major revisions` | `Requires structural redevelopment` and updates `review_history.md`.

---

## 8. Mandatory reporting structures
- **Report A (`chapter_wise_review_reports.md`):** Per-chapter 10-part evaluation (overview,
  quality, strengths, weaknesses, technical mistakes, reader-interest analysis, connections,
  recommended improvements, 5-axis ratings `/10`, final chapter verdict).
- **Report B (`whole_book_evaluation.md`):** 11-part complete-book report (identity, overall
  quality, strengths, weaknesses, chapter comparison, reader interest, emotional/intellectual
  impact, genre/audience suitability, publication readiness, final improvement roadmap, honest
  evidence-based final verdict).

---

## 9. 10 persistent review documentation files (`reports/review_dept/`)
Scaffolded via `python scripts/bookctl.py review-init <dir>` and verified via
`python scripts/bookctl.py review-check <dir>`:
1. `review_department_guidelines.md`
2. `chapter_wise_review_reports.md`
3. `whole_book_evaluation.md`
4. `reader_interest_analysis.md`
5. `strengths_and_weaknesses.md`
6. `publication_readiness_report.md`
7. `review_disagreement_log.md`
8. `revision_priority_tracker.md`
9. `review_history.md`
10. `chapter_quality_tracker.md`

Review documentation never silently overwrites `manuscript.md`.

---

## 10. Research, external knowledge & zero-fabrication rules
Whenever a reviewer faces unfamiliar history, culture, psychology, science/tech, law,
terminology, genre conventions, reader behavior, or market comps, route a targeted query
to **Genre Research (3) / Fact-Checker (12)**. Verify important claims, separate fact from
opinion, cite real sources with dates, and **never fabricate market statistics, sales figures,
reader demographics, competitor titles, or citations**.

---

## 11. Final 15-point quality control checklist
Before closing any review cycle, the Main Orchestrator must verify every item:
- [ ] Every chapter has been reviewed
- [ ] Every relevant specialist has submitted a report
- [ ] Technical mistakes have been identified
- [ ] Storytelling quality has been evaluated
- [ ] Reader interest has been assessed
- [ ] Strengths and weaknesses have been documented
- [ ] Emotional and philosophical depth has been evaluated where relevant
- [ ] Genre expectations have been checked
- [ ] Whole-book structure has been evaluated
- [ ] Major continuity issues have been investigated
- [ ] Conflicting reviewer opinions have been addressed
- [ ] Revision priorities have been established
- [ ] Important strengths are protected
- [ ] The latest review documents have been updated
- [ ] The final decision has been made by the Main Orchestrator

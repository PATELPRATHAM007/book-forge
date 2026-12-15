# Quality Evaluation System

Scores support editorial judgment; they never replace it. A chapter's fate is decided by
(1) critical failures, (2) the minimum thresholds, (3) the Orchestrator's reasoned
judgment. The mean is a tiebreaker.

## Contents
1. Scale anchors · 2. The eleven dimensions · 3. Approval requirements
4. Critical failures · 5. Calibration rules · 6. Non-fiction interpretation

## 1. Scale anchors (apply to every dimension)
| Score | Meaning |
|---|---|
| 10 | Exceptional; would stand beside the best in the genre. Rare |
| 9 | Excellent; no meaningful weaknesses |
| 8 | Strong, publishable; minor polish only |
| 7 | Good, solid; some Major-free weaknesses; acceptable floor for critical dimensions |
| 6 | Adequate but uneven; a reader notices; needs work before it's *good* |
| 5 | Mediocre; Major problems present |
| 4 | Weak; hard-blocks approval |
| 1–3 | Fundamentally broken |
Most first drafts honestly score 5–7. If every chapter is 9s, the scoring is broken.

## 2. The eleven dimensions (what each asks)
1. **story_coherence** *(critical)*: Does cause lead to effect? Are events logical, motivated
   and aligned with the outline? Any plot hole, convenience or unexplained leap?
2. **continuity** *(critical)*: Facts, timeline, locations, world rules, knowledge states,
   transitions with previous chapter. Evidence from the Continuity report.
3. **character_consistency** *(critical)*: Behaviour, voice and motives fit the profile
   and arc position; changes are earned.
4. **narrative_engagement**: Hook, momentum, curiosity, scene purpose; would the reader
   continue?
5. **emotional_impact**: Does the reader feel what the brief intended? Stakes, cost,
   interiority, earned moments, restraint aligned with `adaptive_writing_style_bible.md`.
6. **pacing**: Rhythm of scene/sequel, scene-appropriate speed, compression and expansion,
   no sag/rush.
7. **dialogue**: Distinct voices matching character voice profiles, subtext, function,
   natural rhythm. (N/A allowed only if there is genuinely none, e.g. some non-fiction.)
8. **language_quality**: Prose clarity, freshness, rhythm, mechanics, voice consistency
   with `adaptive_writing_style_bible.md`, absence of AI tics and clichés.
9. **genre_alignment**: Meets the genre/subgenre contract and audience expectations; prose
   and tone fit this book's identity.
10. **factual_accuracy**: Real-world claims verified; invented items clearly invented.
    (N/A allowed only for fiction with no real-world claims; never for non-fiction.)

11. **depth_and_resonance** *(Deep Reader)*: Is the chapter emotionally true, psychologically
    real and meaningful *for what it is trying to be*? Covers emotional authenticity and
    space, psychological realism, theme developed through events (not speeches), subtext and
    evidenced symbolism, and the reader's connection. It is judged against the chapter's
    role and genre: a brisk action chapter or a restrained comedy is not marked down for
    lacking philosophy, and restraint can be the emotion. It is not N/A-able, because every
    chapter must at least be emotionally and psychologically true. Technically flawless
    prose that feels empty, shallow or false scores low here (and fails the gate at ≤5).

Each score needs a **≥12-word written rationale** citing specifics (scene, line, issue ID).

## 3. Approval requirements (enforced by `bookctl gate`)
- All required reviews completed (Reviewer, Continuity, Language Editor, **Deep Reader**;
  Fact-Checker if factual accuracy is scored); revised drafts re-checked.
- **No open critical failure.**
- No dimension ≤ 4 (hard block); every scored dimension ≥ 6.
- story_coherence, continuity, character_consistency each ≥ 7.
- Mean of scored dimensions ≥ 7.5.
- Non-fiction: factual_accuracy ≥ 8.
- **Evidence:** every review in `reviews_completed` exists as a report file with the envelope
  (`protocols.md` §8b); `reviewer` and `continuity` reports exist for the current draft; a report that
  says BLOCK or lists critical failures must be reflected in the scorecard's `critical_failures`;
  the scorecard's `chapter` must match (checked by `bookctl gate` for rubric v2 projects).
- Orchestrator notes of real editorial judgment (≥20 words).
- Verdicts: `PASS_ELIGIBLE` · `REVISION_REQUIRED` · `BLOCKED_CRITICAL` · `ESCALATE` (3rd
  failed cycle) · `INVALID_SCORECARD` and `INCOMPLETE_REVIEW` (scorecard/process omissions: the
  chapter stays in review on the same draft and no cycle is used).
- Gate **warnings** (e.g. identical scores on every dimension) must be acknowledged with a
  reason (`approve --ack-warnings "..."`, logged to `revision_history.md`) or fixed.
- The Orchestrator may *decline* to approve a `PASS_ELIGIBLE` chapter (for example if a
  Major issue was waived but still nags). It may never approve one that is not.

## 4. Critical failures (block regardless of score)
`continuity_break` · `plot_logic_break` · `character_betrayal` (acts against established
psychology without motivation) · `world_rule_violation` · `canon_override_without_approval`
· `approved_chapter_modified` · `pov_or_tense_break` · `user_constraint_violation`
(content limits, locked canon, length, language) · `unsupported_factual_claim` ·
`fabricated_source` · `dropped_thread_unlogged` · `outline_deviation_unapproved`.
Resolution = fix + re-check; you may not downgrade a critical failure because the average
is high. Mark `resolved: true` in the scorecard only after the re-check confirms it.

## 5. Calibration rules (so scores mean something)
- **Evidence first:** score after listing issues; cite them in the rationale.
- **Penalise sameness:** identical scores across all dimensions trigger a warning.
- **Genre-relative:** a quiet literary chapter is not penalised for low "action"; judge
  against its brief.
- **Cycle-relative honesty:** scores of a revised chapter reflect the revised text, not
  effort. Do not inflate because it is cycle 3.
- **Independence:** the Reviewer scores before reading the Writer's Note.
- **Drift check:** every 5 chapters the Orchestrator compares scores against the last 5;
  steady unexplained rises suggest inflation → re-read an early chapter and recalibrate.

## 6. Non-fiction interpretation
story_coherence = argument logic and structure · character_consistency = consistency of
the author's persona, case-study facts, terminology · narrative_engagement = reader
interest and momentum · emotional_impact = resonance/motivation/usefulness to the reader · depth_and_resonance = quality and fairness of the underlying ideas, honest treatment of opposing views, accurate psychology of how people change ·
depth_and_resonance = fairness and depth of ideas, honest treatment of opposing views, resonance with the reader's situation · dialogue = N/A unless interviews/quotes · genre_alignment = fit with the category
(self-help, business, biography...) · factual_accuracy = mandatory, ≥8.

## Scorecard
Projects created before the Deep Reader existed keep the original ten-dimension rubric
(`rubric_version` absent in `state.json`); new projects use version 2 automatically.
Use `templates/scorecard.json`. Save as `reports/ch_NN/scorecard_cK.json`; run
`python scripts/bookctl.py gate <dir> <n> <scorecard>`.

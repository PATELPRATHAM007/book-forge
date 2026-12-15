# Audit Notes: Research, Gaps Found, Changes Made (December 2026)

## Contents
1. What was researched · 2. Gaps found (research-driven) · 3. Defects found (code and process)
4. What changed · 5. Remaining gaps and honest limits

## 1. What was researched
How books are actually produced and published: the editorial stages and their order; the entities
involved (author, readers, editors by type, proofreader, agent, acquisitions/production editors,
designer, typesetter, indexer, distributors/printers, ISBN/metadata); publication pathways;
current rules on **AI-generated vs AI-assisted** content on a major self-publishing platform and on
**copyrightability of AI outputs**; length norms by genre and the role of comparable titles.
Sources are listed at the end of `publishing-ecosystem.md`, `ai-authorship-and-rights.md` and
`market-and-length.md`. Policies were read as of December 2026 and may have changed.

## 2. Gaps found (research-driven)
1. **No professional editing sequence.** One combined "language" pass. Published practice is developmental → line → copyedit → proofread, in that order, ideally by different eyes, proofreading the *formatted* output.
2. **No human-reader plan.** Beta, specialist and sensitivity readers, and a human proofread, are standard; the skill never asked or planned for them and risked implying agents replace them.
3. **AI disclosure and copyright.** A store requires disclosing AI-generated text even after heavy editing, and US copyright needs human authorship (prompts alone are not enough). The skill ignored both, which could harm users who publish.
4. **Publishing entities and routes.** No map of who does what, which jobs are human-only, or what deliverables self-publishing vs agent submission need (metadata, ISBNs per format, query/synopsis/proposal, permissions, front/back matter).
5. **Market factors.** No length sanity check against genre norms, no comps step, no positioning.

## 3. Defects found by auditing the code and running the demo
`final_user` approval unguarded and not required to complete · `final_review` enterable with
unapproved chapters · sign-offs survived a reopen · wrong-chapter scorecards accepted · reviews
claimed without evidence and blocking reports ignorable · process comments leaking into the manuscript
and word counts (surfaced by the new `scan` on the demo) · no target-length tracking.

## 4. What changed
- **Controller:** all defects above fixed; new `final-stage`, `scan` (mechanical proofreading, placeholder/comment/quote/repeat/style-sheet checks, AI-tell and repetition census), reopen `--level`, `--target-words`, `--authorship`, `--publication`, `submit --by`, provenance logging; 19 new tests (54 total).
- **Agents:** Inquiry asks publication/authorship/length/comps/human-review; Copy Editor gains line / copyedit / proofread modes and owns `style_sheet.md`; Writer supports `co_write` and `editor_only` (coach) modes; Orchestrator owns disclosure honesty, provenance, evidence discipline and human-review planning; Final Editor owns stages 1 and 5; S4/S5 expanded.
- **References and templates:** `publishing-ecosystem.md`, `ai-authorship-and-rights.md`, `market-and-length.md`; `templates/publishing/` (beta-reader kit, metadata sheet, query package, non-fiction proposal, permissions log); `provenance_log.md`, `style_sheet.md`.
- **Workflow:** Phase 1 settles authorship/publication; Phase 5 is the professional sequence with human checkpoints.

## 5. Remaining gaps and honest limits
- Still one model playing every role in a normal chat; mitigated, not eliminated. Human readers remain the real quality control.
- `scan` is heuristic (no true grammar engine); proofreading by a person is still advised for anything sold.
- The skill does not talk to stores, agents or ISBN agencies; the user does those steps.
- Legal/policy facts are a snapshot; they will change. The skill points to sources and says to verify.
- The demo project is short (3 of 6 chapters) and predates several new checks; it was kept valid under the original rubric.
- Not researched in depth: accessibility standards for ebooks (listed as a checklist item only), audiobook rules, translation workflows, series bibles beyond a field in the brief, non-English publishing practice.

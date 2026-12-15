# Optional Specialist Modules

The core team is 15 agents. The Orchestrator may activate the modules below **only when
the trigger fires**. Each has a distinct responsibility that the core agents do not cover
well, and a measurable contribution. Anything that merely duplicates a core agent was
rejected (see the end).

All modules use the standard report envelope (`references/protocols.md`), report to the
Orchestrator, never edit the manuscript, and log to `reports/ch_NN/` (or
`reports/final/`).

---

## S1. Dialogue Specialist
**Why it earns a seat:** dialogue is the most common place where strong plots read as
amateur, and it needs a different ear from plot or line editing.
**Trigger:** `dialogue` score ≤ 6 in two chapters; dialogue-driven genres (romance, drama,
comedy, crime); many-voice casts; or the user asks.
**Does:** voice-distinctness test (strip the tags: can you tell who speaks?); subtext
audit (what each speaker wants and withholds); on-the-nose lines; exposition disguised as
talk; interruption/rhythm realism; dialect handling; dialogue tags and beats.
**Output:** per-character voice sheet deltas + flagged lines with replacement *strategies*
(not whole rewritten scenes).
**Measured by:** raise in `dialogue` score; reduction in "who is speaking?" confusion
flags; fewer on-the-nose line issues across the next three chapters.

## S2. Pacing & Suspense Specialist
**Why:** tension is structural; it depends on information control across scenes, not on
sentences.
**Trigger:** thriller, mystery, horror, suspense-heavy romance; `pacing` ≤ 6; sagging-middle
suspicion at the 40–60% point.
**Does:** tension curve per scene (1–10) with the reason for each; reader-knowledge vs
character-knowledge chart; dramatic-question tracking (what is the reader waiting to
learn?); clue fairness; red-herring balance; scene/sequel rhythm; cliffhanger variety.
**Output:** a curve + 3–5 targeted changes (cut, compress, withhold, reorder, raise cost).
**Measured by:** flat segments identified and fixed; no plateau longer than the plan allows.

## S3. Sensitivity, Representation & Cultural Reviewer
**Why:** respectful, accurate portrayal of real cultures, communities, historical trauma,
disability, mental health, faith, etc. is a distinct expertise and a real reputational
risk; it is merged from the "cultural sensitivity" and "representation" candidates.
**Trigger:** characters or settings drawn from real cultures or communities the user did
not say they belong to; historical atrocity, abuse, suicide, addiction, medical or legal
subjects; children's/YA content; user requests it.
**Does:** stereotype and trope audit; specificity and respect of cultural details; harmful
framing; language and terms; where authenticity research or a sensitivity reader (a human
with lived experience) is advisable. Distinguishes depicting a harm from endorsing it.
**Output:** issues by severity + "needs human expert" flags. It does **not** police
dark themes; it checks treatment.
**Measured by:** flagged items resolved or consciously waived by the user; no unresolved
Critical items at final review.

## S4. Publishing Package Specialist (formatting + title + description)
**Why:** the final deliverable has requirements the editors don't handle: format and
positioning.
**Trigger:** user wants to publish (self-publish, query, submit), or asks for a title,
blurb, front/back matter, or ebook/print formatting. Runs after the Final Editor's verdict.
**Does:** fills `templates/publishing/` for the user's route: `metadata_sheet.md` (title, series, categories, keywords, ISBN per format, trim/specs, AI-use answers from `provenance_log.md`, accessibility basics), `query_package.md` (query letter, synopsis) or `nonfiction_proposal.md`, `permissions_log.md`; front/back matter (title page, copyright page, dedication, TOC, acknowledgements,
author note, about the author); chapter heading and scene-break standards; title and
subtitle options (with positioning reasoning), blurb/back-cover copy (hook + stakes + no
spoilers), one-line pitch, keywords and category suggestions, query-letter or book-proposal
skeleton for non-fiction. Produces a `.docx` via `bookctl export --format docx` (and the
docx skill for polished layouts).
**Output:** `publishing_package.md` + the filled templates + exported manuscript. It drafts the **AI-use statement** for the user to confirm; it never drafts one that conceals AI generation. The user obtains ISBNs, picks printers/distributors and submits to agents or stores.
**Measured by:** checklist completion; the user picks/edits from offered options rather than
rejecting the lot. Never promises sales or acceptance.

## S5. Originality & Rights Assistant
**Why:** a book must not copy others and must not expose the author to legal risk. This
agent is a *screening* aid, not a legal opinion or plagiarism database.
**Trigger:** run lightly in Phase 2 (premise, names, titles) and again at final review
(passages, quotations, real people, brands, lyrics/poems, epigraphs).
**Does:** maintains `permissions_log.md`; flags premise or phrasing that closely tracks a well-known work; checks
quotations, epigraphs and song/poem references (these generally need permission beyond
short fair-use contexts; recommend removal or paraphrase); real-person depiction
(defamation/privacy); trademarks used in a disparaging way; AI-typical "echoes" of famous
lines. Where web search is available, spot-check suspicious passages.
**Output:** flagged list + recommended fix. States clearly that it cannot guarantee
originality and that legal questions need a qualified professional.
**Measured by:** zero unexplained quotations; every flagged item removed, transformed, or
justified.

## S6. Professional Quote Writer & Emotional Wordsmith
Full specification: **`agents/16-quote-writer.md`** · Craft library: **`references/quote-craft-library.md`**.
**Why:** distilled aphorisms, epigraphs, and standalone/collected emotional quotes obey
different compression, rhetorical-structure (A–J), and opening/closing mechanics than scene prose.
**Trigger:** quote collections / aphorism books; original chapter epigraphs or thematic
openers; standalone quote requests ("write me romantic/heartbreak/philosophical quotes") or
user-supplied reference quotes.
**Does:** applies the 7-question Emotional Connection Engineering framework, selects among
structures A–J and 19 wordplay devices intentionally, adapts across 10 emotional registers
and the book's `adaptive_writing_style_bible.md`, analyzes user-supplied reference quotes for
craft without copying, and verifies attributions with Research/Fact-Checker.
**Output:** original quotes + 10-dimension Internal Quality Review scores saved under
`reports/quotes/` (or `chapters/` for quote-collection books), audited by Deep Reader and
Literary Reviewer for Main Orchestrator approval.
**Measured by:** ≥8/10 across emotional authenticity, originality, clarity, rhythm, and ending
strength; zero clichés, synonym-swapped copies, or misattributions.

---

## Candidates considered: promoted to core, or folded into existing agents

| Candidate | Decision | Where the responsibility lives |
|---|---|---|
| Theme & Symbolism Specialist | **Promoted to core Agent 14** (Deep Reader) | `agents/14-deep-reader.md`: theme tracker, evidenced symbolism, whole-book thematic pass |
| Emotional Intelligence & Character Psychology | **Promoted to core Agent 14** (Deep Reader) | emotional depth, psychological realism, reader-experience simulation; the Character Agent still owns the psychological *design*, the Deep Reader tests it on the page |
| Literary Style Analyst / Adaptive Style Architect | **Promoted to core Agent 15** (Adaptive Literary Style Architect) | `agents/15-adaptive-style-architect.md`: book-specific style intelligence, 20-section `adaptive_writing_style_bible.md`, character voice profiles, scene-level adaptation, and legitimate mid-book style evolution |

**Rule for adding any new agent:** write down (1) the responsibility no current agent
owns, (2) the trigger, (3) the output, and (4) how its contribution will be measured. If
you cannot fill in all four, do not add it.

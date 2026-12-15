# Example End-to-End Workflow: *The Salt Ledger*

A real run of the skill lives in `examples/salt-ledger/` (project files in
`project/`, draft and report artifacts in `run-artifacts/`). This page narrates it.

> **Scope note (honest):** chapters 1-3 of 6 were written; the interview in Phase 1 is shown in
> **Deep Reader note:** Agent 14 was added after this run; its reports on chapters 1 and 3 are
> retroactive tests (files marked `RETRO`), and the project keeps rubric v1 so its original
> scorecards stay valid.
> `tests/scenario_A_basic_idea.md` and the demo's brief is its outcome; for brevity the demo
> stores the *compiled* foundation documents and not one report per foundation agent. The
> chapter-loop reports, scorecards, ledger, threads and decisions are all real artifacts.

## Contents
1. Session 1: Discovery · 2. Foundation · 3. Planning · 4. Chapter 1 (clean pass)
5. Chapter 2 (blocked, revised) · 6. Chapter 3 (emotionally flat) · 7. Mid-book change
8. Break and resume · 9. What the user saw

## 1. Discovery
User: "A woman inherits a lighthouse and finds a family secret in her father's ledger.
Surprise me on the secret." The Inquiry Agent extracted concept, setting and theme,
asked five questions (language, length, POV, ending, limits) with recommended defaults,
and proposed rather than assumed the rest. The Orchestrator showed a 15-line brief and
recorded the user's yes (`approve-gate brief --by-user`). User-locked canon: Mara, Ilan,
the brass key, the sealed lamp room, the ledger.

## 2. Foundation
Genre → Architect → Character → World reports, then the Orchestrator compiled the Story
Bible. Conflict resolved with a `DECISION`: the Architect wanted Ilan as antagonist; the
Character Agent argued "keeper of silence". Ruling: keeper of silence (serves theme).
Three world Hard Rules were set (tide window, signal only at the lamp-room window, seals
not locks). The user approved the bible.

## 3. Planning
Six chapters, each with a change-test purpose, threads T001–T003 scheduled with due
chapters. `plan-chapters 6`; user approved the outline; `set-phase writing`.

## 4. Chapter 1: first-cycle pass
Writer's Pre-Write Checklist → draft → Reviewer (blind first), Continuity (baseline),
Language → Orchestrator read the chapter, waived one Minor, built the scorecard →
`gate` PASS_ELIGIBLE → `approve` → ledger F001–F008, threads, summary → `lint` ✔.

## 5. Chapter 2: the loop earning its keep
Draft v1 used a key Mara had given away and phoned from a signal-less kitchen; Ilan swore.
Continuity: two Criticals, quoting ch1 and the ledger. Reviewer independently found the
chapter's purpose lost. The Orchestrator verified in the text, merged duplicates, issued a
scoped Revision Order (R1–R4, with a preserve list). v2 passed targeted re-checks → gate →
approval. (`reports/ch02_*` show every step.)

## 6. Chapter 3: correct but dead
v1 scored language 8, emotion 4. The Reviewer's emotional audit named *why* (labelled
emotion, summarised letters, a recap ending, lost archivist voice). The gate blocked.
Orchestrator authorised a full rewrite (the flaw was structural), with a preserve list.
v2 rendered one line of the mother's letter and an act with a cost. After approval `lint`
caught the overdue thread and missing summary until the Continuity Agent updated them.

## 7. Mid-book change
User: "Ilan should be Mara's half-brother." Work froze; the Continuity Agent produced an
Impact Analysis (ch1 optional edit, ch2–3 re-verify, outline ch4–6, new thread T005, risk);
the user chose option B; `reopen 1 --authorized-by user`; one sentence added; ch1
re-approved; ch2–3 re-verified; decision logged in `revision_history.md`.

## 8. Break and resume
`pack` produced a zip. Weeks later: unzip → `resume` → integrity ✔ → "NEXT ACTION: chapter
4" with the reading order. No re-interview; the first message to the user was a four-line
status.

## 9. What the user saw in chat (per chapter)
```
Chapter 2 approved ✔ (cycle 2, 347 words)
Scores: coherence 8 · continuity 8 · characters 8 · engagement 8 · emotion 8 · pacing 8 · dialogue 8 · language 8 · genre 8
What I fixed: a continuity slip (Mara used a key her brother holds) and Ilan's voice; added the beat where she realises the key was never the obstacle.
Decision for you: none. Up next: Chapter 3, the bell.
```
The reports behind that summary stay in files unless the user asks to see them.

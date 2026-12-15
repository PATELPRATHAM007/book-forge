# System Architecture & Responsibility Matrix

## Contents
1. Design principles (and the research behind them)
2. Architecture diagram
3. Platform modes: sequential vs sub-agents
4. Agent responsibility matrix
5. Read/Write matrix
6. Why this is not a collection of disconnected prompts

## 1. Design principles

Grounded in published guidance on agentic systems (notably Anthropic's "Building
effective agents": prefer simple composable patterns; use an *orchestrator-workers*
pattern when subtasks can't be predicted in advance; use an *evaluator-optimizer* loop
when output improves measurably under critique; use programmatic *gates* between chained
steps) and in common professional publishing practice (developmental edit → line edit →
copy edit → proofread; continuity bibles and "series bibles"; fact-checking
as a separate function).

| Principle | How it is implemented here |
|---|---|
| **Orchestrator-workers** | The Orchestrator decomposes work per phase/chapter, delegates, and synthesises. It decides; workers advise |
| **Evaluator-optimizer** | Writer (generator) ↔ Reviewer/Deep Reader/Continuity/Language/Fact (evaluators) ↔ Orchestrator (judge) in bounded cycles (max 3) |
| **Prompt chaining with gates** | Phases and chapters are chained; `bookctl` gates are programmatic checks that stop a chapter from advancing unless criteria are met |
| **Separation of concerns** | Each agent has one expertise, explicit inputs/outputs and a *non-goal* list; reviewers can't write, writers can't approve |
| **State outside the context window** | 15 core source-of-truth files + working records + `state.json`; hash-locked approved chapters; `resume` rebuilds the state; the context window is a cache, not the memory |
| **Structured outputs** | Report envelope, issue format, scorecard JSON, ledger and thread line formats, linted |
| **Human-in-the-loop** | Three mandatory user gates, escalation rules, autonomy modes, an explicit change-control path |
| **Context management** | Tiered loading policy (`memory-structure.md`): summaries and ledgers for the whole book, full text only for the previous chapter |
| **Evaluation and testing** | Rubric + critical-failure rules; scenario tests A–G (`testing.md`); script unit tests |
| **Error handling** | Rejection of vague reports, hash checks, cycle caps, escalation, recovery procedures |
| **Simplicity** | Core team of 15 + 4 Review Department specialists (17–20) + S1–S6 optional modules on triggers; no agent exists without a measurable job |

Known limits to be honest about: a model that both writes and reviews can share blind
spots (mitigated by role isolation, evidence-based continuity checks, and the user's
gates, but not eliminated); LLM scores are noisy (hence rationale requirements and
critical-failure rules over averages); a whole novel exceeds one session (hence the
session protocol). Human judgment on taste remains the user's.

## 2. Diagram

```
                        ┌────────────────────────────┐
        USER ◄────────► │  1 MAIN ORCHESTRATOR /     │◄──── bookctl (state, gates, locks)
   (gates G1-G3, G5)    │    CHIEF EDITOR            │
                        └───────┬────────────────────┘
     TASK / REVISION_ORDER ▼    ▲ REPORT (structured only)
 ┌──────────────┬──────────────┼──────────────┬───────────────┐
 │ DISCOVERY    │ FOUNDATION   │ WRITING LOOP │ FINAL / REVIEW DEPT   │
 │ 2 Inquiry    │ 3 Genre Res. │ 8 Writer     │ 13 Final Ed. (Dept 6) │
 │              │ 4 Architect  │ 9 Reviewer   │ 14 Deep Rdr. (Dept 7) │
 │              │ 5 Character  │ 10 Continuity│ 15 Style Arch.        │
 │              │ 6 World      │ 14 Deep Rdr. │ 17 Market/Reader (3)  │
 │              │ 7 Planner    │ 11 Copy Ed.  │ 18 Strengths/Wk  (4)  │
 │              │ 15 Style Arch│ 12 Fact-Chk  │ 19 Ch. Evaluator (5)  │
 │              │              │ (+S1,S2,S3,S6│ 20 Genre/Aud.    (8)  │
 │              │              │              │ (+S4, S5)             │
 └──────────────┴──────────────┴──────────────┴───────────────────────┘
        ▲ read / write ▼   persistent memory: 15 core files + adaptive style bible + state.json + reports/ + chapters/
```

## 3. Platform modes

**Mode A: Sequential role-play (default; claude.ai and any single-model chat).** One
model plays each role in turn. Fidelity comes from: re-reading the agent file and its
inputs for each role, saving each report to a file, role-isolation rules (blind first
read, evidence-based checking), and the programmatic gate. Reports are real files, so a
later "agent" reads the earlier one rather than remembering it.

**Mode B: Sub-agents (Claude Code, Cowork, API orchestration).** Reviewer, Deep Reader, Continuity,
Language Editor and Fact-Checker run as independent parallel sub-agents given only their
declared inputs; the Writer and Orchestrator stay sequential. The Orchestrator passes file
paths, not pasted content. Everything else is identical, so a project can move between
modes (the files are the contract).

Never assume parallelism exists. If unsure, use Mode A.

## 4. Agent responsibility matrix

R = responsible (does it) · A = accountable (decides) · C = consulted · I = informed ·
V = verifies

| Activity | Orch | Inq | Genre | Arch | Char | World | Plan | Writer | Rev | Cont | Copy | Fact | Final | Deep | Style |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Understand user needs / brief | A | R | I | I | I | I | I | | | | | | | | I |
| Genre conventions & research | A | C | R | C | C | C | | | | | | V | | | C |
| Story architecture & structure | A | C | C | R | C | C | C | | | | | | | C | C |
| Characters & arcs | A | C | C | C | R | C | C | | | V | | | | C | C |
| Adaptive style architecture & evolution | A | C | C | C | C | C | I | C | V | | C | C | C | V | R |
| World & setting rules | A | C | C | C | C | R | C | | | V | | V | | | C |
| Chapter-by-chapter plan | A | | | C | C | C | R | I | | C | | | | | C |
| Write chapter | A | | | | C | C | | R | | | | | | | C |
| Independent literary review | A | | | | | | | | R | | | | | | C |
| Emotional, psychological & thematic depth review | A | | | C | C | | | | C | | | | C | R | C |
| Continuity & ledger | A | | | | | | | C | | R | | | V | | |
| Grammar / copy edit | A | | | | | | | | | | R | | | | C |
| Fact verification | A | | | | | | | | | | | R | V | | |
| Resolve conflicts, revision plan | R/A | | | | | | | I | C | C | C | C | | C | C |
| Chapter approval | R/A | | | | | | | I | I | I | I | I | | I | I |
| Final manuscript evaluation | A | | | | | | | | | C | | C | R | C | C |
| Canon/ledger/thread upkeep | A | | | | | | | C | | R | | | V | | |

Unique ownership: the **Adaptive Literary Style Architect (Agent 15)** owns
`adaptive_writing_style_bible.md` (with Orchestrator approval for major overall identity
shifts); the **Deep Reader** alone owns the emotional/psychological/thematic depth judgment
and the theme tracker; only the **Orchestrator** approves; only the **Writer** changes
manuscript text; only the **Continuity Agent** edits the ledger/threads (on the Writer's
proposals); only the **user** approves gates G1–G3, G5 and canon changes.

## 5. Read/Write matrix

See `memory-structure.md` §Ownership. Rule of thumb: agents *read* widely but *write* only
their own files; every write that changes canon is logged in `revision_history.md`.

## 6. Why this is not a collection of disconnected prompts

1. **Shared state:** agents don't need each other's memory; they share files.
2. **Contracts:** every handoff has a schema (report envelope, scorecard, ledger format).
3. **Control flow:** phases, gates and the chapter loop are enforced by `bookctl`, not
   by hope.
4. **Adversarial checks:** the roles that evaluate are different from the role that writes,
   and a rule prevents the writer from approving itself.
5. **Traceability:** every approved sentence has a draft hash, a scorecard, reports and
   a decision trail.

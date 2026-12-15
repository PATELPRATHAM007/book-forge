# Agent Communication Protocols

Agents never "chat" with each other. They exchange **structured files** through the
Orchestrator. This is what makes the system auditable and what lets it survive a lost
context window.

## Contents
1. Message types
2. Report envelope (every agent report)
3. Issue format
4. Severity scale
5. Precedence of authority (conflict resolution)
6. Consolidated Revision Plan (Orchestrator → Writer)
7. Escalation
8. Role-isolation rules (sequential platforms)
9. Where reports are stored

---

## 1. Message types

| Type | From → To | Purpose |
|---|---|---|
| `TASK` | Orchestrator → agent | Assign work with inputs, constraints, deliverable, and files to read |
| `REPORT` | agent → Orchestrator | Findings in the envelope below. The only way agents speak |
| `REVISION_ORDER` | Orchestrator → Writer | Specific, bounded, actionable change instructions |
| `DECISION` | Orchestrator → all | Records a ruling on a conflict; logged in `revision_history.md` |
| `ESCALATION` | agent/Orchestrator → user | A question only the user can answer, or a change that alters approved canon |

## 2. Report envelope

Every agent report starts with this header. Save to
`reports/ch_NN/<agent>_c<cycle>.md` (chapter work) or `reports/<phase>/<agent>.md`.

```yaml
---
report: <agent name>
subject: <chapter N | story bible | outline | whole manuscript>
cycle: <revision cycle number>
inputs_read: [every file actually read, with chapter numbers]   # honesty log
verdict: PASS | PASS_WITH_NOTES | REVISE | BLOCK
critical_failures: [type: where]       # see bookctl CRITICAL_FAILURE_TYPES; [] if none
confidence: high | medium | low        # and why, if not high
---
```

Body: **(1) Summary** (≤5 lines) → **(2) Issues** (format below) → **(3) What works**
(specific strengths, so revision does not destroy them) → **(4) Questions for the
Orchestrator** (ambiguities in canon the agent could not resolve itself).

`inputs_read` is not decoration. A Continuity report that does not list the previous
chapter and the ledger is invalid and gets re-run.

## 3. Issue format

```
### ISSUE <agent-prefix>-<chapter>-<n>
Location:   Chapter 4, scene 2, paragraph 6 (quote ≤ 15 words to anchor it)
Problem:    What is wrong, stated precisely
Why:        Why a reader/editor would care (effect on the reader or on canon)
Severity:   Critical | Major | Minor | Polish
Evidence:   Ledger ID / earlier chapter + location / style-guide rule (if applicable)
Fix:        Specific revision instruction (what to change, what to preserve)
Do-not-touch: Material that is working and must survive the fix
```

Each issue also carries a Review Department **issue category**:
`Objective error` | `Continuity issue` | `Craft issue` | `Reader-experience issue` | `Creative opinion`.
An issue without a location and a concrete fix is rejected by the Orchestrator as
"vague comment" and sent back to the reporting agent.

## 4. Severity scale

- **Critical**: a contradiction of canon, broken plot logic, character acting against
  established psychology without a motivated reason, a violated world rule, an
  unsupported/fabricated factual claim, a user-constraint violation, unapproved change
  to approved material. *Blocks approval regardless of scores.*
- **Major**: materially weakens the chapter (flat climax, confusing scene, dead dialogue,
  big pacing sag, missing connection to an earlier event). Must be fixed or consciously
  waived by the Orchestrator with a written reason.
- **Minor**: noticeable but local (a repetitive image, a clumsy transition). Fix in the
  current revision if cheap; otherwise log.
- **Polish**: preference-level. Never causes a revision cycle on its own.

## 5. Precedence of authority (how the Orchestrator resolves conflicts)

1. **Safety and legality** (no content outside the user's stated limits; no copying of
   others' text; no fabricated sources).
2. **User-locked canon** in `project_brief.md`.
3. **Approved Story Bible**, `adaptive_writing_style_bible.md`, and `writing_style_guide.md`.
4. **Approved earlier chapters** (they are facts of the book; changing them needs a
   documented reopen).
5. **Approved outline** (the Writer may not deviate without an approved change).
6. **Agent recommendations**, weighed by the agent's domain: the Continuity Agent wins
   on facts; the Reviewer wins on reader experience and craft; the Deep Reader wins on
   emotional/psychological truth and thematic coherence (but never on changing the author's
   intended message); the Adaptive Literary Style Architect wins on book-wide stylistic
   identity and distinguishing legitimate style evolution from drift (within user-locked
   creative authority); the Language Editor wins on mechanics; the Fact-Checker wins on
   real-world truth; the Writer wins on voice where the style bible/guide are silent.

When two agents of equal standing disagree (e.g. Reviewer: "cut this flashback";
Architect: "this flashback seeds the twist"), the Orchestrator decides by asking
*which choice better serves the approved promise to the reader*, records a `DECISION`
with the reasoning, and tells the losing agent what was decided. Do not average opinions.

## 6. Consolidated Revision Plan (Orchestrator → Writer)

Use `references/revision-templates.md`. Non-negotiables:

- Each instruction is tied to a source issue ID.
- Each instruction names the location, the change, and what to preserve.
- Instructions the Orchestrator chose **not** to pass on are listed with the reason.
- The Writer is told the *scope*: "revise only the listed passages". Everything else is
  frozen text. Fixes are made as targeted edits, not a full rewrite, unless the
  Orchestrator ruled the chapter structurally unsound.
- If two instructions interact (fixing the dialogue changes a later reveal), the
  Orchestrator sequences them and says so.

## 7. Escalation

Escalate to the **Orchestrator** when an issue cannot be fixed inside the chapter
(needs an outline change, a canon change, or a decision between legitimate options).

Escalate to the **user** when the fix would:
- alter user-locked canon or approved earlier chapters,
- change the ending, a major character's arc, or the genre/tone promise,
- require a creative choice the brief marks as the user's,
- or remain unresolved after 3 failed review cycles on the same chapter.

An escalation to the user must be short: the problem in two sentences, 2–3 concrete
options with consequences (including impact on already-approved chapters), and the
Orchestrator's recommendation. Never escalate with an open-ended "what should I do?".

## 8. Role-isolation rules (sequential platforms)

When one model plays all roles, quality collapses unless the roles are kept honest:

1. **Switch explicitly.** Before each role, re-read that agent's file and its listed
   inputs. State `ROLE: <agent>` at the top of the saved report.
2. **Blind first read.** The Reviewer's and the Deep Reader's first passes see only the chapter and the
   Story Bible (and brief). It must not read the Writer's self-notes or intent statements until its
   independent assessment is saved.
3. **Evidence over memory.** Continuity checks compare the draft against the files
   (`continuity_ledger.md`, `chapter_summaries.md`, the previous approved chapter's text),
   never against what "I remember writing".
4. **Reviewers do not rewrite.** A reviewer may quote a short sample of a fix inside an
   issue, but never delivers a replacement chapter.
5. **No self-congratulation.** A Writer's self-check is a checklist, not a review. The
   Writer cannot pass its own chapter.
6. **Adversarial intent.** The Reviewer and Continuity agent are rewarded for finding
   real problems, not for agreeing. A report with zero issues must justify why, with
   evidence of what was checked.

If the platform supports sub-agents (Claude Code, Cowork), run Reviewer, Deep Reader, Continuity,
Language Editor and Fact-Checker as **parallel, independent** sub-agents with only their
declared inputs. Writer and Orchestrator stay sequential.

## 8b. Evidence rule (enforced by `bookctl gate` for rubric v2 projects)
A review counts only if it **exists as a file** `reports/ch_NN/<prefix>_c<K>.md` with the envelope
(`inputs_read`, `verdict`). `K` is the **draft number** (absolute, continues across reopens).
Prefixes: `reviewer`, `deep_reader`, `continuity`, `language`, `fact`. `reviewer` and `continuity`
must exist for the *current* draft (re-check after every revision); the others may be an earlier
draft's report if the Orchestrator judged a re-run unnecessary. If a current report's verdict is
`BLOCK` or lists `critical_failures`, the scorecard must record a critical failure: the Orchestrator
cannot silently overrule a blocking report (it may only mark the failure resolved after the re-check).

## 9. Where reports are stored

```
reports/
  discovery/inquiry_c1.md
  foundation/genre_research_c1.md, architect_c1.md, character_c1.md, world_c1.md,
             style_architect_c1.md, orchestrator_decisions.md
  planning/planner_c1.md
  style/style_update_chNN.md (adaptive style evolution proposals)
  quotes/<batch_or_theme>_c1.md (S6 Quote Writer deliverables & quality reviews)
  review_dept/               (10 persistent Multi-Agent Review Dept files via `review-init`)
  ch_04/reviewer_c1.md, deep_reader_c1.md, continuity_c1.md, language_c1.md, fact_c1.md,
        revision_plan_c1.md, reviewer_c2.md, continuity_c2.md ...
  ch_04_scorecard_v2.json    (written by bookctl gate)
  final/final_editor_c1.md, deep_reader_book.md
  theme_tracker.md           (Deep Reader's running theme/motif table)
```

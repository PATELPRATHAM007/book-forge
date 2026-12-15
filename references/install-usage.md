# Installation & Usage

## Contents
1. Install · 2. Requirements · 3. Starting a book · 4. Working in sessions
5. Resuming · 6. Common requests · 7. Using only part of the system
8. Troubleshooting · 9. Extending the skill

## 1. Install
- **Claude.ai / Claude app:** download `book-forge.skill`, then upload it where you manage
  skills in your account settings (the exact menu name varies by app version). It triggers automatically on book-writing
  requests. If your organisation restricts uploads, an admin can add it.
- **Claude Code / Cowork:** place the `book-forge/` folder under `~/.claude/skills/` (or the
  project's `.claude/skills/`). Sub-agents are available there; the skill will use parallel
  review agents when the platform supports it.
- **No installation of the skill?** Paste `SKILL.md`'s content as a system/prompt and keep
  the folder next to the chat; the agent files are read on demand.

## 2. Requirements
Python 3.8+ for `scripts/bookctl.py` (standard library only; `python-docx` optional for
`.docx` export). Web search, if available, strengthens the Genre and Fact-Checking agents.
Without a code environment the workflow still runs: the agents follow the same steps and
keep the same files by hand, but the programmatic gate and hash-locking are lost, so the
Orchestrator must apply `quality-rubric.md` manually and say so.

## 3. Starting a book
Just say what you want ("Help me write a thriller about…", "I want to write a self-help book
on…"). Give as much or as little as you like; you will be asked only for what's missing.
Say "surprise me" about anything you want invented. Anything you specify becomes **locked canon**.

## 4. Working in sessions
Expect: Discovery → Foundation → Planning (three approvals from you), then chapters. Choose
how often to check in: `every_chapter`, `every_5_chapters`, or `milestones_only`. A whole
book is many sessions. At the end of each, you get a project zip: **download and keep it**.
In the Claude app the working folder does not persist between conversations; the zip is
your save file.

## 5. Resuming
Start a new chat, upload the zip, say "continue my book". The Orchestrator runs `resume`,
verifies integrity, tells you where things stand, and continues without re-asking.

## 6. Common requests
| You say | What happens |
|---|---|
| "I want to change [character/plot]" | Impact analysis → your approval → documented changes |
| "Review chapter 7 of my draft" | Reviewer + Continuity + Language reports (needs a bible, or builds a light one) |
| "Make it more [tone]" | Style-guide change logged; Writer revises scoped passages |
| "Skip the review for now" | Offer a lighter autonomy mode; the chapter gate is not removed |
| "Export" | `export --format docx` (+ optional Publishing Package module) |

## 7. Using only part of the system
- **Story bible only:** Phases 1–2.
- **Outline only:** Phases 1–3.
- **Editing an existing manuscript:** import chapters as drafts (`chapters/`), build the bible
  and ledger backwards from the text (Continuity Agent), then run the chapter review loop
  on each chapter; use `reopen`-style revision orders for fixes.
- **Continuity audit:** Continuity Agent in audit mode across a manuscript, producing a ledger
  and contradiction report.

## 8. Troubleshooting
| Symptom | Fix |
|---|---|
| `Draft changed after the gate ran` | Re-run review and `gate` on the current draft |
| `INVALID_SCORECARD` | Add ≥12-word rationales; N/A only where allowed |
| `INCOMPLETE_REVIEW` | A review or the re-check flag is missing; fix the scorecard and re-run `gate` (no cycle used) |
| `ESCALATE` | Stop polishing prose; look for the upstream cause (brief/outline/canon) or ask the user |
| `lint` OVERDUE thread | Resolve it, re-plan with a logged decision, or mark `dropped-intentional` with a reason |
| `verify` modified approved text | Restore from the zip or `reopen` with a documented reason |
| `No report file for 'X'` / `missing the report envelope` | Save the review as `reports/ch_NN/<prefix>_c<K>.md` with `inputs_read` and `verdict`, then re-run `gate` |
| `Scorecard is for chapter N` | Wrong scorecard file; use the one for this chapter |
| `scan` errors | Clear placeholders, leftover `<!-- -->` comments, repeated words, mixed quote styles, style-sheet `avoid:` hits |
| `Cannot enter 'final_review'` | Every planned chapter must be approved first |
| Proofread stage refuses | Needs a fresh `export` made during the stage, unchanged, and a clean `scan` |
| Store asks if text is AI-generated | Answer truthfully; see `references/ai-authorship-and-rights.md` and `provenance_log.md` |
| Prose feels generic | Check `prose-craft.md` §6; add recurring tics to the style guide's watch list |
| Context is long and the model forgets | End the session, `pack`, start a fresh chat and `resume` |

## 9. Extending
Add an agent only if you can write its unique responsibility, trigger, output and how its
value is measured (see `agents/optional-specialists.md`). Add a genre to
`genre-playbooks.md`. Change thresholds at the top of `bookctl.py` and update
`quality-rubric.md` and the tests together. Re-run the tests after any edit.

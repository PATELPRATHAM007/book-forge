# Persistent Memory & Documentation

The files are the source of truth. The conversation is a convenience. If they disagree,
the files win; if two files disagree, see the precedence list in `protocols.md` §5.

## Contents
1. Project folder layout
2. File ownership matrix
3. Context loading policy (what to read when)
4. Update protocol after each chapter
5. Ledger and thread line formats
6. Backups, packing, and recovery

## 1. Layout

```
<book-slug>/
  state.json                  machine state: phase, gates, per-chapter status/hash/cycle
  project_brief.md            1  user requirements + locked canon
  story_bible.md              2  authoritative synthesis
  genre_research.md           3
  character_profiles.md       4
  world_building.md           5
  master_story_outline.md     6
  chapter_outline.md          7
  continuity_ledger.md        8  machine-linted fact lines
  unresolved_plot_threads.md  9  machine-linted thread lines
  writing_style_guide.md      10  compact mechanics & watch-list
  adaptive_writing_style_bible.md  20-section dynamic writing style bible (Agent 15)
  chapter_summaries.md        11
  reviewer_feedback.md        12 append-only
  revision_history.md         13 append-only (decisions, retcons, reopens)
  manuscript.md               14 REBUILT from approved chapters (process comments stripped); never hand-edit
  project_progress.md         15 first file read on resume
  provenance_log.md           who contributed what (auto-appended on approve; user input logged by hand)
  style_sheet.md              copy editor's decisions; the `avoid:` lines are machine-checked by `scan`
  chapters/                   ch_NN_draft_vK.md, ch_NN_approved.md (hash-locked), line edits
  reports/                    all agent reports and scorecards; theme_tracker.md (Deep Reader)
```
Create with `python scripts/bookctl.py init <dir> --title ... --category fiction|nonfiction --genre ...`.

## 2. Ownership (who may write what)

| File | Writes | Everyone else |
|---|---|---|
| project_brief | Inquiry (Orchestrator confirms; user approves) | read |
| story_bible | Orchestrator | read |
| genre_research | Genre Research; Fact-Checker (verification log) | read |
| character_profiles | Character | read; propose via report |
| world_building | World-Building | read; propose via report |
| master_story_outline | Architect | read |
| chapter_outline | Planner (changes only via a logged DECISION) | read |
| continuity_ledger, unresolved_plot_threads | Continuity (from Writer's proposals) | read |
| adaptive_writing_style_bible | Adaptive Literary Style Architect (Orchestrator approves major changes) | read; propose updates via report |
| writing_style_guide | Orchestrator (w/ Style Architect, Writer + Copy Editor) | read; propose patterns |
| chapter_summaries | Writer drafts; Continuity verifies | read |
| reviewer_feedback | Reviewer, Orchestrator (decisions) | read |
| revision_history | Orchestrator | read |
| manuscript.md / approved chapters | `bookctl` only | read-only |
| project_progress | Orchestrator | read |
| provenance_log | `bookctl approve` (auto) + Orchestrator | read |
| style_sheet | Copy Editor | read |
| chapters/*_draft_*, Writer's Note | Writer | read |

## 3. Context loading policy

Never load the whole book into context "to be safe": it dilutes attention and fails
for long books. Load by tier:

| Tier | Material | Who loads it | When |
|---|---|---|---|
| **0 Always** | `project_progress.md`, `story_bible.md`, `adaptive_writing_style_bible.md`, `writing_style_guide.md` | Orchestrator, Writer | every session/chapter |
| **1 Per chapter** | this chapter's outline block + next 2–3 blocks; characters present; locations used; world Hard Rules; open threads; ledger lines for these characters/locations/objects | Writer, Continuity | each chapter |
| **2 Adjacent text** | previous approved chapter in **full** (voice, ending state) | Writer, Continuity, Reviewer | each chapter |
| **3 Compressed history** | `chapter_summaries.md` (all) | Writer, Continuity, Orchestrator | each chapter |
| **4 On demand** | an older chapter's full text | any | only to verify a specific fact/echo/callback; use summaries to find where |
| **5 Whole book** | `manuscript.md` in sections | Final Editor | final review only |

Search the ledger by subject rather than reading it linearly once it grows (use
`grep -n "subject" continuity_ledger.md`). If the ledger exceeds ~400 lines, split it
into `continuity_ledger.md` (active) + `continuity_ledger_archive.md`, keeping retcon
chains intact, and note the archive in project_progress.

## 4. Update protocol after each approved chapter

1. `chapter_summaries.md`: `## Chapter N: Title` + 120–200-word entry.
2. `continuity_ledger.md`: all new facts, knowledge changes, object moves, timeline.
3. `unresolved_plot_threads.md`: statuses; new threads with due chapters.
4. `reviewer_feedback.md`: summary of issues and how they were resolved; new recurring
   tics → `writing_style_guide.md`; legitimate style evolution → `adaptive_writing_style_bible.md`
   Adaptive Evolution Log (with Orchestrator `DECISION` if major).
5. `revision_history.md`: decisions and waivers for this chapter.
6. `project_progress.md`: last approved, next chapter, open decisions.
7. `python scripts/bookctl.py lint <dir>` → must pass.

## 5. Line formats (machine-checked)

Ledger:
`- [F012] ch:3 | type: knowledge | Mara | Mara learns the ledger was forged (Ilan does not know) | status: established`

Thread:
`- T004 | opened: ch2 | status: open | due: ch9 | Who sent the unsigned warning letter? | resolution: n/a`
`- T001 | opened: ch1 | status: resolved | due: ch6 | Where is the missing key? | resolution: ch6`

Valid ledger types: fact, timeline, object, relationship, rule, location, knowledge.
Valid ledger statuses: established, intentional-mystery, unreliable, flashback, retconned.
Valid thread statuses: open, resolved, carried, dropped-intentional.

## 6. Backups, packing, recovery

- End of every session: `python scripts/bookctl.py pack <dir>`; give the user the zip.
- On resume the zip is unzipped and `bookctl resume` rebuilds the picture.
- Approved chapters are SHA-256-locked. `verify` detects out-of-process edits.
- Do not store secrets or personal data beyond what the book needs.
- On platforms with persistent storage (Claude Code, local folders) the folder itself is
  the project; `pack` is optional but still a good checkpoint.

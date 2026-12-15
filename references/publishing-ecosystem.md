# The Publishing Ecosystem: Who Does What, and What Book Forge Covers

Published guidance from author associations, publishers and distributors describes the same
cast of roles. This page maps each role to what Book Forge can and cannot do, so the user is
never told the AI team replaces a human whose job it cannot do.

## Contents
1. Roles and who covers them · 2. The professional editorial sequence
3. Human review plan (beta, specialist, sensitivity, professional edit)
4. Publication pathways · 5. Production and distribution factors · 6. Sources

## 1. Roles and who covers them
Legend: **Covered** = a Book Forge agent does the substance · **Assisted** = agent prepares, a human
decides/does · **Human-only** = out of scope; Book Forge only prepares the hand-off.

| Entity / role | What they do | Book Forge |
|---|---|---|
| **Author** | Owns the idea, the decisions and the rights | The user. Always. Locked canon, approvals, the final word |
| **Beta readers** | Real readers show where the book loses people | **Human-only**; kit and intake in `templates/publishing/beta_reader_kit.md` |
| **Specialist / expert reader** | Checks accuracy of a profession, place, medicine, law | **Human-only**; Fact-Checker flags what needs one |
| **Sensitivity / authenticity reader** | Lived-experience read of representation | **Human-only**; S3 module prepares and triages |
| **Developmental (structural) editor** | Structure, argument, pacing, character, whether the book keeps its promise | **Covered (AI approximation):** Story Reviewer + Deep Reader + Continuity + Final Editor developmental pass |
| **Line editor** | Voice, sentence-level rhythm, flow | **Covered:** Copy Editor, *line-edit mode* |
| **Copy editor** | Grammar, consistency, style sheet, facts-in-passing | **Covered:** Copy Editor, *copyedit mode*, with `style_sheet.md` |
| **Fact-checker** | Verifies claims | **Covered** where tools allow; non-fiction needs human verification of high-risk claims |
| **Proofreader** | Last read of the *formatted* pages for what everyone missed | **Assisted:** Copy Editor *proofread mode* + `bookctl scan` on a fresh export; a human proofreader is still advised |
| **Literary agent** | Sells the book to publishers, negotiates the contract | **Human-only**; the query package skeleton is prepared (S4) |
| **Acquisitions / commissioning editor** | Decides whether the house buys the book; shepherds it | **Human-only** |
| **Production editor** | Project-manages copyedit, design, typesetting, proofs, print | **Assisted** (the Orchestrator plays this for the project's internal flow) |
| **Cover designer / illustrator** | The cover and any art | **Human-only** (AI images carry disclosure and rights questions: see `ai-authorship-and-rights.md`) |
| **Typesetter / interior formatter** | Page layout, ebook build | **Assisted:** `export --format docx`; professional layout is human work |
| **Indexer** | Back-of-book index (non-fiction) | **Human-only** (term lists can be prepared) |
| **ISBN agency / metadata** | Identifiers per format; catalogue data | **Assisted:** `templates/publishing/metadata_sheet.md`; the user obtains ISBNs |
| **Printer / POD service, distributor, wholesaler** | Print and fulfilment; reach into stores | **Human-only**; the user picks the route |
| **Marketing / publicity / sales** | Positioning, reviews, retail relationships | **Assisted:** blurb, pitch line, keywords (S4); the rest is human |
| **Rights, permissions, legal** | Quotations, lyrics, images, defamation/privacy, contracts | **Assisted:** S5 screen + `permissions_log.md`; **not legal advice** |

## 2. The professional editorial sequence (and why the order matters)
Author-association and publisher guidance agree on a fixed order, each pass narrower than the last
and each assuming the one before is finished: **developmental → line → copyedit → proofread**.
(The order avoids paying to polish sentences that structural edits will delete.) Recommended
practice: at least two rounds of professional editing, ideally three, ideally with different
people for fresh eyes; beta readers do not replace editors; proofread the *formatted* output,
since layout introduces its own errors. Book Forge Phase 5 enforces this order
(`bookctl final-stage`), with reopen "levels" that send the book back to the right stage when a
change is made (`workflow.md` §7).

## 3. Human review plan (decide in Phase 1; revisit before Phase 5)
- **Always recommended:** at least some human eyes before publication: a beta reader or two,
  and a human proofread or editorial pass if the book will be sold.
- **Specialist topics** (medicine, law, finance, a real culture or community, trauma, history of a
  place): a qualified human reader. State the topic and whether one is arranged in brief §24.
- **Memoir/biography/real people:** a legal/privacy read for defamation and consent.
- **Ask the user once**, early, what human review they intend and plan Phase 5 around it. Never
  imply the agents are a substitute for an editor, an agent or a lawyer.

## 4. Publication pathways (the choice changes deliverables)
| Path | What it needs | Book Forge deliverables |
|---|---|---|
| **Personal / private** | Nothing external | Clean manuscript |
| **Self-publishing** (retail stores + print-on-demand, wide distribution via distributor) | You act as publisher: editing, cover, formatting, ISBNs, metadata, pricing, marketing, platform AI-disclosure answers | Manuscript, metadata sheet, blurb/keywords, front/back matter, permissions log, provenance + disclosure notes |
| **Traditional** (agent → publisher; non-fiction may go straight to proposals) | Query/synopsis or proposal, polished samples, a finished and edited manuscript (fiction), comps, agent/publisher AI policies | `query_package.md` or `nonfiction_proposal.md`, synopsis, comps analysis |
| **Hybrid / assisted publishers** | Due diligence on fees and rights | Same as self-publishing; advise the user to verify the contract and costs independently |
Fiction generally needs a finished manuscript before querying; non-fiction is often sold on a
proposal plus samples. Word-count norms (debut especially) matter to agents: see `market-and-length.md`.

## 5. Production and distribution factors Book Forge keeps on the checklist
Trim size and paper (affect cover and page count) · ISBN per format · metadata, categories and
keywords · front/back matter · accessibility basics (real text, heading structure, alt text,
reflowable ebook; verify each retailer's current requirements) · permissions · AI-disclosure answers
· price and territories · print-on-demand vs offset · ARC/advance readers and reviews ·
dates (hard deadlines belong to the user).

## 6. Sources consulted (December 2026; terms and policies change: verify before acting)
- Alliance of Independent Authors (selfpublishingadvice.org): editing stages, "at least two
  rounds, ideally three", beta readers are not a substitute for professional editing.
- Fiverr editorial-stages guide; David Gaughran, *Editing a Book*; The Creative Penn (Joanna Penn):
  stage order and scope; beta/specialist/sensitivity readers.
- Penguin (publishing jargon buster); IngramSpark (understanding the publishing process); UBC
  Press, AU Press and Simon & Schuster pages; Catherine Forrest, *Make the Dream Work*;
  MIPA's "Publishing Possibilities 2025" notes: roles, production flow, distribution, POD, ISBN, indexing.

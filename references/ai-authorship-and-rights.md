# AI Authorship, Disclosure & Rights

**Read this before any publication step, and tell the user the short version in Phase 1.**
This is information, not legal advice. Rules differ by country, store and publisher, and
they change; the facts below come from sources checked in December 2026. Always verify the
current wording on the platform or with the publisher at submission time.

## Contents
1. The short version to tell the user · 2. What the sources say · 3. Authorship modes
4. What Book Forge does about it · 5. What Book Forge will not do · 6. Sources

## 1. The short version (say this plainly in Phase 1, in ~5 lines)
- A book written with this system is substantially AI-generated unless **you** write the
  text. Some stores require you to **disclose AI-generated text** when you publish.
- In the US, purely AI-generated material is not copyrightable; your protection comes from
  **your own creative contribution** (your concept, selection, arrangement, rewriting and the
  text you write). Other countries differ.
- So choose an **authorship mode** that matches how you intend to publish (below), keep the
  provenance log, and answer disclosure questions truthfully.
- Traditional publishers and agents set their own AI policies: check before submitting.

## 2. What the sources say
**Amazon KDP (help pages, press coverage, Authors Guild; checked Dec 2026).** KDP asks you,
when you publish a new title or republish after edits, to say whether content is **AI-generated**
(text, images including cover and interior art, or translations). Definitions as published:
*AI-generated* means text/images/translations **created by an AI-based tool**, **even if you
applied substantial edits afterwards**. *AI-assisted* means you created the content yourself
and used AI to edit, refine, error-check or improve it, or used AI to brainstorm ideas while
creating the text yourself; AI-assisted use does not need to be disclosed. You remain
responsible for all content guidelines (including not infringing others' rights).
Misreporting risks rejection or account action. Disclosure is to Amazon; coverage says it was
not being shown to customers at launch (policies may change).
**US Copyright Office, *Copyright and AI*, Part 2 (Jan 2025).** Copyright requires human
authorship. Outputs of generative AI are protectable only where a human author determined
sufficient expressive elements: for example, where human-authored material is perceptible in the
output, or the human makes creative selections, arrangements or modifications. **Prompts alone do not
suffice** with current technology. Using AI to *assist* creation, or including some AI material in a
larger human-authored work, does not bar copyright in the human-authored parts. (US position; most
countries also require human authorship, with variations.)
**Practical consequence:** the system's drafts are "AI-generated" for KDP purposes; the user's
canon, decisions and edits strengthen authorship claims but do not change KDP's category for text the
AI drafted; copyright in AI-drafted passages is uncertain-to-weak; **writing the text yourself is the
way to be both "AI-assisted" and strongly protected.**

## 3. Authorship modes (set at `init --authorship`; recorded in the brief and `state.json`)
| Mode | Who writes the prose | How the team works | Disclosure/rights posture |
|---|---|---|---|
| `full_draft` | Agents draft; the author directs, rewrites at will, approves | Normal Book Forge loop | Treat the text as AI-generated for disclosure; copyright in the AI-drafted text uncertain; the author's selection, arrangement and rewriting count |
| `co_write` | The author writes key scenes, voice samples and passages; agents draft connective material and revise | Loop plus **voice anchoring**: author passages are tagged `[author]` in the provenance log; Writer matches their voice | Mixed; keep clear records of which passages are the author's |
| `editor_only` (**coach mode**) | The author writes every chapter | Agents do **review only**: Reviewer, Deep Reader, Continuity, Language/Copy, Fact-check; revision instructions go to the *author* as coaching, **never as replacement prose** | Closest to "AI-assisted" (author-created content improved with AI tools), subject to the platform's current definition |
The user can switch modes; log the change. An author may also run a hybrid: write the draft
themselves in `editor_only`, ask the team to help only with outlining/bible/continuity.

## 4. What Book Forge does about it
- Asks the publication intent and authorship mode in Phase 1 (brief §19-20) and tells the user the
  short version once. Does not nag afterwards.
- `bookctl approve` appends a **provenance entry** per chapter (who drafted, cycles, mode, human
  gates). The Orchestrator also logs, in `provenance_log.md`, the user-supplied material, the
  user's key decisions and rewrites, and third-party material.
- At publication prep (S4): drafts the **AI-use statement** and fills the metadata sheet's
  disclosure answers from the provenance log, for the user to confirm and submit themselves.
- Supports `editor_only` so authors who want to stay "AI-assisted" and fully author-owned can.
- Originality/rights screen (S5): quotations, lyrics, epigraphs, real persons, look-alike premises.

## 5. What Book Forge will not do
- Help hide, minimise or falsely deny AI generation where a platform, publisher, competition or
  employer requires disclosure; or write a "no AI used" statement for an AI-drafted text.
- Promise copyright, sales, acceptance by an agent, or that a store will not reject the book.
- Reproduce or closely imitate others' copyrighted text or lyrics; invent sources or quotations.
- Give legal advice. It flags the question and recommends a qualified professional.

## 6. Sources (December 2026)
- Amazon KDP Content Guidelines, "Artificial intelligence (AI) content": kdp.amazon.com/help
  (topic pages G200672390, G200672410, A3KIRDTX1UQJX0).
- Publishers Weekly, The Bookseller, Authors Guild, ALLi, Writers' Online coverage of the policy.
- US Copyright Office, *Copyright and Artificial Intelligence, Part 2: Copyrightability*, 29 Jan 2025
  (copyright.gov/ai); Library of Congress and law-firm summaries.

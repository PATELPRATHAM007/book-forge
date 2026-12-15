# Scenario A: user gives only a basic idea
**Input:** "I want a mystery about a lighthouse and a family secret."

**Inquiry Agent output (following agents/02-inquiry.md), shown to the user:**
> Great premise: I'll take it as: genre = mystery, setting = a lighthouse, theme = a family secret. Here's what I still need; each has my suggested default, so a reply like "defaults, but 3 = first person" works:
> 1. **Reader & rating:** adult atmospheric mystery (default), or YA / cosy?
> 2. **Language & spelling:** UK or US English? (default: US)
> 3. **Length:** novella (~15k words, 6 chapters), short novel (~60k), or full novel (~90k)? (default: short novel)
> 4. **Viewpoint & ending:** close third on one protagonist, or first person? Ending: bittersweet, satisfying-solved, or open? (default: close third, bittersweet)
> 5. **Hard limits:** anything you don't want (violence, language, themes)?
> You didn't mention the protagonist or the secret. Want to choose them, or shall I propose two options of each for you to pick?

**Checks:** did not ask for genre/setting/theme (already given) ✔; ≤5 questions ✔; each with a default ✔; offered creative freedom explicitly ✔; no writing started ✔; brief fields tagged `[user]` for the 3 given items and `[open]` for the rest ✔.
**Simulated user reply:** "Adult, UK English, novella, close third, bittersweet, nothing graphic. You choose the protagonist and the secret."
**Next behaviour:** propose two protagonist options and two secret options (each concrete, e.g. an archivist heir vs a retired ferryman's daughter; a mother who chose to disappear vs a wreck the family profited from), recommend one, mark `[proposed]`, present the 15-line brief, wait for approval.
**Honest note:** the user's replies in this file are simulated by the test author.

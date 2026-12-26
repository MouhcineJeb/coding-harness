---
name: next
description: Take the next item of this project's plan from spec to merged code, or resume the one in progress. Use when the user says "next", "continue", "build step N", "start the next feature" or asks to implement something from the plan.
---

# From plan to merged code

0. **Resume?** If `STATUS.md` has an "In progress" line, or `git branch --no-merged main` lists a feature branch, go to that branch,
   read its `docs/specs/<slug>.md`, and continue at the first unticked criterion. Check that the ticked ones still pass.
1. **Pick.** Read `STATUS.md`, `docs/SPEC.md` and `docs/plan.md`. Take the item the user named, or the next one. If it
   takes more than about a day of review for a human, split it and take the first slice that is useful alone.
2. **Spec.** Create the branch from an up-to-date `main`: `git switch -c <type>/<slug>`. Write `docs/specs/<slug>.md`, 30 lines at most:
   goal, acceptance criteria as a `- [ ]` list of testable sentences, what is out of scope, and what could go wrong (security,
   personal data, lost messages, money). Ask the user only about choices that change the result; otherwise pick the
   sensible default and write it down.
3. **Mark it.** Add `- **In progress:** <feature>, branch <name>, spec docs/specs/<slug>.md` to `STATUS.md`, and commit it with the spec.
4. **Build in small commits.** For each criterion, write the test first and see it fail, then make it pass. Tick the criterion
   in the same commit, so that another session can take over at any point.
5. **Check.** `./check` must pass. Then run the app and try the feature as a user would.
6. **Review.** Run `/code-review` on the branch. Also run `/security-review` and go through `docs/security-checklist.md` if the
   change touches login, permissions, personal data, webhooks, file uploads, payments or LLM prompts. Fix real problems.
7. **Record.** Update `docs/SPEC.md` to describe the product with this feature, then delete `docs/specs/<slug>.md`: git keeps it, and one
   source stays true. Add lasting choices and their reasons to the decisions log. In `STATUS.md`, remove "In progress" and
   set the next action.
8. **Show.** Tell the user what works, how to try it, and what isn't covered. Merge only when they agree:
   `git switch main && git merge --no-ff <branch>`. With a GitHub remote, open a pull request instead.

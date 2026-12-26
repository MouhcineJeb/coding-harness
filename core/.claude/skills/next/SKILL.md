---
name: next
description: Take the next item of this project's plan from spec to merged code. Use when the user says "next", "build step N", "start the next feature" or asks to implement something from the plan.
---

# From plan to merged code

1. **Pick.** Read `STATUS.md` and `docs/plan.md` if they exist. Take the item the user named, or the next one. If it
   takes more than about a day of review for a human, split it and take the first slice that is useful alone.
2. **Spec.** Write `docs/specs/<slug>.md`, 30 lines at most: goal, acceptance criteria as testable sentences, what is out
   of scope, and what could go wrong (security, personal data, lost messages, money). Ask the user only about choices
   that change the result; otherwise pick the sensible default and write it down.
3. **Branch.** `git switch -c <type>/<slug>` from an up-to-date `main`.
4. **Build in small commits.** For each acceptance criterion, write the test first and see it fail, then make it pass.
5. **Check.** `./check` must pass. Then run the app and try the feature as a user would.
6. **Review.** Run `/code-review` on the branch. Also run `/security-review` and go through `docs/security-checklist.md` if the
   change touches login, permissions, personal data, webhooks, file uploads, payments or LLM prompts. Fix real problems.
7. **Show.** Tell the user what works, how to try it, and what isn't covered. Merge only when they agree:
   `git switch main && git merge --no-ff <branch>`. With a GitHub remote, open a pull request instead.
8. **Record.** Update `STATUS.md` and the decisions log if the project has them.

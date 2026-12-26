<!-- harness:start (managed by coding-harness, edit your own rules outside this block) -->
## Engineering rules
- To build something from the plan, use the `next` skill: spec, branch, tests, check, review, merge.
- `docs/SPEC.md` says what the product does today. Read it before changing behaviour, and update it in the same branch.
- **Done** means: acceptance criteria tested, `./check` passes, the feature was tried in the running app, and the review
  findings are fixed. Never weaken a check, delete a test or add a suppression just to pass: explain and ask.
- Work on branches. The user decides merges, pushes, releases and anything paid or public.
- Smallest change that does the job. No abstraction, option or dependency without a present need.
- Every behaviour gets a test, and every bug gets a test that fails first. Test through the public entry point (HTTP) where
  practical. External APIs are faked; normal tests are free and work offline.
- Access is denied by default. Every query on customer data is limited to that customer, with a test that tries to cross over.
- Validate external input at the edge. Never log message content, personal data or secrets. Never read or print `.env`.
- LLM features: evals live in `evals/`, outside `./check` because they cost money. They have a spending limit and
  prompt-injection cases. Read the transcripts, not only the scores, before changing model or prompt.
- Verify library and API facts in current documentation before relying on them.
<!-- harness:end -->

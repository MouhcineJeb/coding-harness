# Coding harness

Takes over when a side project's idea, scope and stack are decided and coding starts. `core/` works for any stack,
`java-spring/` adds the gates for Java 25, Spring Boot 4 and Gradle.

Needs: Java 25, Docker (for releases), Python 3, `brew install gitleaks trivy`.

## Start a new project

    ~/coding-harness/new-project ~/my-idea com.example.myidea

This creates a Spring Boot project with the harness adopted, checked and committed. Write the scope in `docs/plan.md`, start
Claude Code there, and type `/next`.

## Adopt it in an existing project
1. The project is a git repository with everything committed, with one Spring Boot app built by Gradle Kotlin. Then:

       git switch -c chore/harness
       python3 ~/coding-harness/adopt.py .            # --app . if build.gradle.kts is at the root

2. Do what it prints: lock the dependencies, format the code, fix what `./check` finds, commit, merge.
3. Restart Claude Code in the project, so that it loads the hooks and the skill.

Existing files are never overwritten, except for a marked block in `CLAUDE.md`, a plugin line in the two Gradle files and
missing lines in `.gitignore`. After cloning a project elsewhere, run `git config core.hooksPath .githooks` once.

## Daily work
Tell Claude `/next`, or "build step 1". It writes a short spec, creates a branch, writes tests and code, runs `./check`,
reviews, then shows you the result. You decide the merge.

If a session stops halfway, `/next` resumes it: `STATUS.md` names the feature in progress, and its spec in `docs/specs/` shows which
criteria are done. When the feature is finished, its lasting rules move to `docs/SPEC.md`, which describes the whole product.

`./check` is the only gate, the same for you, Claude and CI. After changing a dependency, run
`./gradlew dependencies --write-locks`. To fix formatting, run `./gradlew spotlessApply`.

## Release
`scripts/release 1.0.0` on `main`: checks, builds the Docker image, starts it, waits for a healthy answer, then tags. It pushes
nothing. Settings needed to start go in `app/release.env`, never real secrets.

## What each part prevents
| Part | Prevents |
|---|---|
| Spotless | Diffs full of formatting noise |
| Error Prone, compiler warnings as errors | Known bug patterns, warnings nobody reads |
| ArchUnit | Package cycles, controllers using the database, the project's own forbidden dependencies |
| Gitleaks, on commit and on history | Published keys |
| Locked dependencies, Trivy | Known vulnerabilities, builds that change by themselves |
| Pre-commit hook | Committed `.env`, work directly on `main` |
| Claude hook `guard.py`, `.env` deny rules | Lost work, deleted databases, exposed secrets when permission prompts are off |
| Claude hook `check_before_stop.py` | "Done" while the checks fail |
| `next` skill, rules in `CLAUDE.md` | Code without a spec, tests or review |
| `docs/SPEC.md` | Each session guessing from the code what the product should do |
| `docs/security-checklist.md` | Forgotten access, privacy and LLM risks, which tools can't see |
| GitHub Actions | A check skipped locally, and new vulnerabilities in code nobody touches |
| Release script | A tagged version that doesn't start |

`guard.py` stops accidents. It is not a sandbox: a determined command can get around it.

## Update
Change the harness here, commit, then run `adopt.py --update` on a branch of each project and read the `git diff`.
When a project hits a problem that a check could have caught, add the check here.

## Not covered yet
- PostgreSQL, migrations and tests on a real database: add them to `java-spring/` with the first project that needs them.
- Hosting, backups and monitoring.

Left out on purpose: SonarQube, coverage targets, custom agents, and a second static analyser. Add one only when a real
problem calls for it.

## License
MIT, see `LICENSE`.

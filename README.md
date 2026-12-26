# Coding harness

Takes over when a side project's idea, scope and stack are decided and coding starts. `core/` works for any stack,
`java-spring/` adds the gates for Java 25, Spring Boot 4 and Gradle.

Needs: Java 25, Docker (for releases), Python 3, `brew install gitleaks trivy`.

## Adopt it in a project
1. New project only: create it in `app/` from https://start.spring.io (Gradle Kotlin, Java 25, Web, Actuator).
2. The project is a git repository with everything committed. Then:

       git switch -c chore/harness
       python3 ~/coding-harness/adopt.py .            # --app . if build.gradle.kts is at the root

3. Do what it prints: lock the dependencies, format the code, fix what `./check` finds, commit, merge.
4. Restart Claude Code in the project, so that it loads the hooks and the skill.

Existing files are never overwritten, except for a marked block in `CLAUDE.md`, a plugin line in the two Gradle files and
missing lines in `.gitignore`. After cloning a project elsewhere, run `git config core.hooksPath .githooks` once.

## Daily work
Tell Claude `/next`, or "build step 1". It writes a short spec, creates a branch, writes tests and code, runs `./check`,
reviews, then shows you the result. You decide the merge.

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
| `docs/security-checklist.md` | Forgotten access, privacy and LLM risks, which tools can't see |
| GitHub Actions | A check skipped locally, and new vulnerabilities in code nobody touches |
| Release script | A tagged version that doesn't start |

`guard.py` stops accidents. It is not a sandbox: a determined command can get around it.

## Update
Change the harness here, commit, then run `adopt.py --update` on a branch of each project and read the `git diff`.
When a project hits a problem that a check could have caught, add the check here.

## Not covered yet
- PostgreSQL, migrations and tests on a real database: add them to `java-spring/` with the first project that needs them.
- Hosting, backups and monitoring. The GitHub Actions workflow has never run: it needs a repository on GitHub.

Left out on purpose: SonarQube, coverage targets, custom agents, and a second static analyser. Add one only when a real
problem calls for it.

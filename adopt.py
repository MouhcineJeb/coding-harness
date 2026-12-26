#!/usr/bin/env python3
"""Adds or updates the harness in a git project. Never overwrites a file that differs: it reports it instead.

Usage: python3 adopt.py <project> [--app app] [--profile java-spring] [--update]
  --app     folder of the Gradle project inside the repository ("." if it is the root)
  --update  replace harness files that differ (review with git diff afterwards)
"""
import argparse, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
START, END = "<!-- harness:start", "<!-- harness:end -->"

def git(project, *args):
    return subprocess.run(["git", "-C", project, *args], capture_output=True, text=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("project", type=Path)
    parser.add_argument("--app", default="app")
    parser.add_argument("--profile", default="java-spring")
    parser.add_argument("--update", action="store_true")
    args = parser.parse_args()
    project, app = args.project.resolve(), args.project.resolve() / args.app
    if not (project / ".git").exists():
        sys.exit("Not a git repository. Run git init and commit first, so that everything can be undone.")
    if git(project, "status", "--porcelain").stdout:
        sys.exit("Uncommitted changes: commit them first.")
    mains = [f for f in app.glob("src/main/java/**/*.java") if "@SpringBootApplication" in f.read_text()]
    if not (app / "build.gradle.kts").exists() or len(mains) != 1:
        sys.exit(f"{app} needs a build.gradle.kts and one @SpringBootApplication class. New project: see the README.")
    package = re.search(r"^package ([\w.]+);", mains[0].read_text(), re.M).group(1)
    todo = []

    def install(source, target, own=False):
        """own: the project is expected to change this file, so an existing one is always kept."""
        text = source.read_text().replace("@APP_DIR@", args.app).replace("@PACKAGE@", package)
        if target.exists() and target.read_text() != text:
            if own:
                return print(f"kept     {target.relative_to(project)}")
            if not args.update:
                return todo.append(f"{target.relative_to(project)} exists and differs: merge by hand, or use --update")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)
        target.chmod(source.stat().st_mode & 0o777)
        print(f"written  {target.relative_to(project)}")

    core, profile = HERE / "core", HERE / args.profile
    for source in sorted(f for f in core.rglob("*") if f.is_file() and "__pycache__" not in f.parts):
        if source.name != "CLAUDE.harness.md":
            install(source, project / source.relative_to(core), own=source.name == "SPEC.md")
    for source in sorted(f for f in profile.rglob("*") if f.is_file()):
        relative = source.relative_to(profile)
        if relative.parts[0] == "app":
            install(source, app / Path(*relative.parts[1:]), own=source.name in ("Dockerfile", ".dockerignore"))
        elif source.name == "ArchitectureTest.java":
            install(source, app / "src/test/java" / package.replace(".", "/") / source.name, own=True)
        else:
            install(source, project / relative)

    # The rules live in a marked block, so the project's own CLAUDE.md stays untouched around it.
    claude, block = project / "CLAUDE.md", (core / "CLAUDE.harness.md").read_text().strip()
    text = claude.read_text() if claude.exists() else ""
    if START in text:
        text = text[:text.index(START)] + block + text[text.index(END) + len(END):]
    else:
        text = (text.rstrip() + "\n\n" if text else "") + block + "\n"
    claude.write_text(text)

    settings = app / "settings.gradle.kts"
    text = settings.read_text() if settings.exists() else ""
    if "build-logic" not in text:
        if "pluginManagement" in text:
            todo.append('settings.gradle.kts: add includeBuild("build-logic") inside pluginManagement')
        else:
            settings.write_text('pluginManagement { includeBuild("build-logic") }\n\n' + text)
    build = app / "build.gradle.kts"
    text = build.read_text()
    if "harness.java-quality" not in text:
        text, count = re.subn(r"^plugins \{\n", 'plugins {\n    id("harness.java-quality")\n', text, count=1, flags=re.M)
        build.write_text(text) if count else todo.append('build.gradle.kts: add id("harness.java-quality") to plugins')
    if "spring-boot-starter-actuator" not in text:
        todo.append("build.gradle.kts: add spring-boot-starter-actuator, used by scripts/release for its health check")

    ignore = project / ".gitignore"
    lines = ignore.read_text().splitlines() if ignore.exists() else []
    missing = [l for l in (".env", ".env.*", "!.env.example", ".claude/settings.local.json", "__pycache__/") if l not in lines]
    if missing:
        ignore.write_text("\n".join(lines + missing) + "\n")
    git(project, "config", "core.hooksPath", ".githooks")

    print("\nTo do:")
    for item in todo + [f"cd {args.app} && ./gradlew dependencies --write-locks && ./gradlew spotlessApply",
                        "./check, fix what it finds, then commit on a branch"]:
        print(" -", item)

if __name__ == "__main__":
    main()

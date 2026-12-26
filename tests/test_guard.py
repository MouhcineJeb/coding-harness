"""python3 tests/test_guard.py"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent.parent / "core/.claude/hooks"))
from guard import problem

BLOCKED = [
    "git push --force", "git push -f origin x", "git push origin main -f", "git reset --hard HEAD~1", "cd a && git clean -fd",
    "git checkout -- .", "git restore .", "git branch -D x", "git commit --no-verify -m x", "git commit -nm x",
    "ALLOW_MAIN=1 git commit -m x", "rm -rf /", "rm -rf ~", "rm -rf .", "rm -fr *", "rm -r -f ..", "rm -rf .git",
    "rm -rf app/.git/", "docker compose down -v", "docker volume rm db", "docker system prune -af",
    "psql -c 'DROP TABLE guests'", "cat app/.env", "head -1 .env", "source .env", "cp .env /tmp/x", "grep KEY ./app/.env",
    "git config core.hooksPath /dev/null", "git config --local core.hookspath ''", "git config set core.hooksPath x",
    "git config --unset core.hooksPath", "git config unset core.hooksPath", "git -c core.hooksPath=/dev/null commit -m x",
    "git config core.hooksPath .githooks-off", "git config 'core.hooksPath' /tmp", "git config --remove-section core",
]
ALLOWED = [
    "git push", "git push --force-with-lease", "git push -u origin feat/x", "git commit -m 'never git reset --hard'",
    'git commit -am "drop table notes"', "git commit --amend --no-edit", "rm -rf build/", "rm -rf app/build", "rm file.txt",
    "cat .env.example", "git checkout main", "git restore src/A.java", "docker compose down", "ls -a", "git branch -d x",
    "cat > x.md <<'EOF'\ngit reset --hard\nEOF", "rm -rf /tmp/scratch/x", "git diff --stat .", "git reset HEAD a",
    "git config core.hooksPath", "git config --get core.hooksPath", "git config get core.hooksPath | cat",
    "git config core.hooksPath 2>/dev/null", "git config core.hooksPath; ./check", "git config core.hooksPath .githooks",
]
missed = [c for c in BLOCKED if not problem(c)]
wrong = [(c, problem(c)) for c in ALLOWED if problem(c)]
print(f"{len(BLOCKED)} to block, missed: {missed}\n{len(ALLOWED)} to allow, wrongly blocked: {wrong}")
sys.exit(bool(missed or wrong))

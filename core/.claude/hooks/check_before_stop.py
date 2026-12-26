"""Stop hook: Claude can't finish while ./check fails on changed code.

Runs only when files other than docs changed since the last pass. Blocks once per stop, so Claude can still
stop to report a problem it can't solve; the user then sees that the checks are failing.
"""
import hashlib, json, os, subprocess, sys

def git(*args):
    return subprocess.run(["git", *args], capture_output=True).stdout

def fingerprint():
    """Hash of every tracked or new file's content, docs excluded."""
    digest = hashlib.sha256()
    for name in sorted(set(git("ls-files", "-z", "--cached", "--others", "--exclude-standard").split(b"\0"))):
        if name and not name.endswith(b".md") and os.path.isfile(name):
            digest.update(name + b"\0" + hashlib.sha256(open(name, "rb").read()).digest())
    return digest.hexdigest()

event = json.load(sys.stdin)
os.chdir(os.environ.get("CLAUDE_PROJECT_DIR", "."))
if not os.path.exists("check") or not git("rev-parse", "--git-dir"):
    sys.exit(0)
marker = os.path.join(git("rev-parse", "--absolute-git-dir").decode().strip(), "harness-check-ok")
current = fingerprint()
if os.path.exists(marker) and open(marker).read() == current:
    sys.exit(0)
result = subprocess.run(["./check"], capture_output=True, text=True)
if result.returncode == 0:
    with open(marker, "w") as f:
        f.write(current)
elif event.get("stop_hook_active"):
    print(json.dumps({"systemMessage": "Harness: ./check still fails. The work is not done."}))
else:
    print("./check fails. Fix it, or tell the user plainly what still fails.\n" + result.stdout[-6000:], file=sys.stderr)
    sys.exit(2)

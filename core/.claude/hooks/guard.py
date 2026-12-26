"""PreToolUse hook: refuses shell commands that destroy work or expose secrets.

A safety net against accidents, not a sandbox: a determined command can get around it.
"""
import json, re, sys

RULES = [
    (r"\bgit\s+push\b.*(\s--force(?!-with-lease)\b|\s-[a-zA-Z]*f\b)", "force push rewrites shared history"),
    (r"\bgit\s+reset\b.*--hard", "discards uncommitted work: commit or stash first"),
    (r"\bgit\s+clean\b.*\s-[a-zA-Z]*f", "deletes untracked files for good"),
    (r"\bgit\s+(checkout|restore)\b.*\s(--\s+)?\.(\s|$)", "discards all uncommitted work"),
    (r"\bgit\s+branch\b.*\s-D\b", "can delete unmerged commits"),
    (r"\bgit\b.*--no-verify|\bALLOW_MAIN=", "bypasses the commit checks"),
    # Reading core.hooksPath, or setting it to .githooks, is fine
    (r"(?i)\bgit\b.*(\bcore\.hooksPath=|unset\b.*\bcore\.hooksPath|--remove-section\s+core\b"
     r"|\bcore\.hooksPath['\"]?\s+(?!\.githooks(\s|$)|\d*>|\|)\S)", "turns off the commit checks"),
    (r"\bgit\s+commit\b.*\s-[a-zA-Z]*n[a-zA-Z]*\b", "bypasses the commit checks"),
    (r"\brm\s+(-\w+\s+)*-\w*[rR]\w*\s+(-\w+\s+)*[\"']?(/|~|\$HOME|\.git|\.\.|\.|\*)[\"']?/?(\s|$)", "deletes far too much"),
    (r"\brm\b.*\s[\"']?(\S*/)?\.git/?[\"']?(\s|$)", "deletes the project history"),
    (r"\bdocker\s+(volume\s+(rm|prune)|system\s+prune)|\bdocker[ -]compose\b.*\bdown\b.*(\s-v\b|--volumes)", "deletes databases kept in Docker volumes"),
    (r"\b(drop\s+(table|database|schema)|truncate\s+table)\b", "destroys data: use a migration"),
    (r"\b(cat|less|more|head|tail|grep|rg|sed|awk|cp|base64|source|open|bat|nl|strings)\b[^|;&]*(^|[\s/\"'=])\.env(?!\.example)\b", "would expose secrets"),
]

def strip_text(command):
    """Drops heredoc bodies and commit messages: writing about a command is not running it."""
    command = re.sub(r"<<-?\s*(['\"]?)(\w+)\1[^\n]*\n.*?\n\s*\2\b", " ", command, flags=re.S)
    return re.sub(r"(\s-\w*m|\s--message)[ =]?(\"(?:\\.|[^\"\\])*\"|'[^']*')", r"\1 MSG", command)

def problem(command):
    for part in re.split(r"[\n;]|&&|\|\|", strip_text(command)):
        for pattern, reason in RULES:
            if re.search(pattern, part, re.I if "drop" in pattern else 0):
                return reason
    return None

if __name__ == "__main__":
    reason = problem(json.load(sys.stdin).get("tool_input", {}).get("command", ""))
    if reason:
        print(f"Blocked by the harness: {reason}. If it is really needed, ask the user to run it with `! <command>`.", file=sys.stderr)
        sys.exit(2)

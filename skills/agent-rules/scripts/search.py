import os
import sys

real, *args = sys.argv[1:]
tool = os.path.basename(real).removesuffix(".vendor")
home = os.path.expanduser("~")
claude = home + "/.claude/projects"
codex = home + "/.codex/sessions"
roots = {home + "/.claude", home + "/.codex", claude, codex}
recursive = tool == "rg"
if tool == "grep" or "--hidden" in args or any(a.startswith("-uu") for a in args):
    roots.add(home)
pattern = False
options = True
paths = []
values = {"-e", "--regexp", "-f", "--file"}
skip = {"-A", "-B", "-C", "-m", "-g", "-t", "-T", "--include", "--exclude",
        "--exclude-dir", "--glob", "--type", "--type-not", "--max-count",
        "--after-context", "--before-context", "--context", "--max-depth"}
it = iter(args)
for arg in it:
    if options and arg == "--":
        options = False
    elif options and arg.startswith("-") and arg != "-":
        if arg in values:
            pattern = True
            next(it, None)
        elif arg in skip:
            next(it, None)
        elif arg in ("--recursive", "--dereference-recursive", "--directories=recurse", "-drecurse"):
            recursive = True
        elif arg in ("-d", "--directories") and tool == "grep":
            recursive = next(it, None) == "recurse"
        elif arg.startswith(("--regexp=", "--file=", "-e", "-f")) or arg == "--files":
            pattern = True
        elif not arg.startswith("--"):
            recursive |= "r" in arg or "R" in arg
            if arg.endswith(("e", "f")):
                pattern = True
                next(it, None)
    elif not pattern:
        pattern = True
    else:
        paths.append(arg)

def refuse():
    print("T3 skipped a broad transcript search to protect the shared VPS disk. "
          "Choose one worktree or session first, or read its workflow journal.", file=sys.stderr)
    sys.exit(2)

scopes = set()
for arg in paths or (["."] if pattern else []):
    path = os.path.abspath(arg)
    if recursive and path in roots:
        refuse()
    if path.startswith(claude + "/") and "/memory/" not in path:
        scopes.add(path[len(claude)+1:].split("/", 1)[0])
    elif path.startswith(codex + "/"):
        scopes.add(tuple(path[len(codex)+1:].split("/", 3)[:3]))
    if len(scopes) > 4:
        refuse()

os.execv(real, [tool, *args])

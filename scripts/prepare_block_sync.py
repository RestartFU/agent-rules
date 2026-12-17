import argparse
import subprocess
from pathlib import Path

from agents_block import region, with_rules


def git(*args):
    return subprocess.check_output(["git", "--literal-pathspecs", *args])


def updates(source, files):
    data = source.read_bytes()
    bounds = region(data)
    if bounds is None:
        raise ValueError("the source has no Agent Rules block")
    block = data[bounds].replace(b"\r\n", b"\n")
    root = Path.cwd()
    for file in files:
        path = Path(file)
        if (path.is_absolute() or ".." in path.parts or path.suffix.lower() != ".md"
                or path.resolve() != root / path or not path.is_file()):
            raise ValueError(f"{file}: expected a regular Markdown file inside the checkout")
        original = git("show", f"HEAD:{path.as_posix()}")
        bounds = region(original)
        if bounds is None:
            raise ValueError(f"{file}: sync the block manually before enabling automation")
        yield path, with_rules(original, block, bounds)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("operation", choices=("prepare", "verify"))
    parser.add_argument("source", type=Path)
    parser.add_argument("files", nargs="+")
    args = parser.parse_args()

    try:
        expected = dict(updates(args.source, args.files))
        if args.operation == "prepare":
            if git("status", "--porcelain", "--untracked-files=no"):
                raise ValueError("expected a clean checkout")
            for path, contents in expected.items():
                if path.read_bytes() != contents:
                    path.write_bytes(contents)
        else:
            if git("diff", "--cached", "--name-only") or git("diff", "--summary", "HEAD"):
                raise ValueError("validation staged changes or changed file modes")
            changed = set(git("diff", "--name-only", "-z", "HEAD").decode().split("\0")) - {""}
            if changed - {path.as_posix() for path in expected}:
                raise ValueError("validation edited other tracked files")
            for path, contents in expected.items():
                if path.read_bytes() != contents:
                    raise ValueError(f"{path}: expected only the proposed rules block update")
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()

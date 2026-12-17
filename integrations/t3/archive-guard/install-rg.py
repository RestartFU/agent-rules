import fcntl
import os
import sys
from pathlib import Path


def install(packages, guard):
    current = packages / "current"
    if not current.is_symlink():
        return

    version = current.readlink().name
    directory = packages / "releases" / version / "codex-path"
    if not version or version == ".." or directory.resolve(strict=True) != directory:
        sys.exit("Unexpected Codex package directory")
    if not os.access(guard, os.X_OK) or not guard.with_suffix(".py").is_file():
        sys.exit("T3 search guard is missing")

    rg = directory / "rg"
    vendor = directory / "rg.vendor"
    target = os.path.relpath(guard, directory)
    if rg.is_symlink():
        if rg.readlink() == Path(target) and not vendor.is_symlink() and os.access(vendor, os.X_OK):
            return
        sys.exit("Unexpected Codex rg link")
    if not rg.is_file() or not os.access(rg, os.X_OK):
        sys.exit("Missing Codex rg executable")
    with rg.open("rb") as binary:
        if binary.read(4) != b"\x7fELF":
            sys.exit("Unexpected Codex rg format")

    if vendor.is_symlink() or not vendor.exists() or not vendor.samefile(rg):
        saved = directory / f".rg.vendor-{os.getpid()}"
        os.link(rg, saved)
        saved.replace(vendor)
    link = directory / f".rg.guard-{os.getpid()}"
    link.symlink_to(target)
    link.replace(rg)
    print(f"T3 search guard installed for Codex {version}")


def uninstall(packages, guard):
    restores = []
    for release in sorted((packages / "releases").glob("*")):
        directory = release / "codex-path"
        if directory.resolve() != directory:
            continue
        rg = directory / "rg"
        if not rg.is_symlink() or rg.resolve() != guard:
            continue
        vendor = rg.with_name("rg.vendor")
        if vendor.is_symlink() or not vendor.is_file() or not os.access(vendor, os.X_OK):
            sys.exit(f"Missing or invalid backup: {vendor}")
        restores.append((vendor, rg))
    for vendor, rg in restores:
        vendor.replace(rg)
        print(f"Restored {rg}")


def main():
    if len(sys.argv) < 2 or sys.argv[2:] not in ([], ["--uninstall"]):
        sys.exit("Usage: install-rg.py HOME [--uninstall]")
    home = Path(sys.argv[1]).resolve(strict=True)
    guard = home / ".local/share/t3-archive-guard/search"
    packages = home / ".codex/packages/standalone"
    if not packages.exists():
        return
    fd = os.open(packages, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        action = uninstall if sys.argv[2:] else install
        action(packages, guard)
    finally:
        os.close(fd)


if __name__ == "__main__":
    main()

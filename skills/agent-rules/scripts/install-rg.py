import os
import sys
from pathlib import Path

home = Path(sys.argv[1]).resolve(strict=True)
guard = home / ".local/share/t3-archive-guard/search"
packages = home / ".codex/packages/standalone"
current = packages / "current"
if not current.is_symlink():
    sys.exit(0)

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
    if os.readlink(rg) == target and os.access(vendor, os.X_OK):
        sys.exit(0)
    sys.exit("Unexpected Codex rg link")
if not rg.is_file() or not os.access(rg, os.X_OK):
    sys.exit("Missing Codex rg executable")
with rg.open("rb") as binary:
    if binary.read(4) != b"\x7fELF":
        sys.exit("Unexpected Codex rg format")

if not vendor.exists() or not vendor.samefile(rg):
    saved = directory / f".rg.vendor-{os.getpid()}"
    os.link(rg, saved)
    saved.replace(vendor)
link = directory / f".rg.guard-{os.getpid()}"
link.symlink_to(target)
link.replace(rg)
print(f"T3 search guard installed for Codex {version}")

import base64
import json
import os
from pathlib import Path
import selectors
import shutil
import subprocess
from sys import argv
import tempfile
import time
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "plugins/agent-rules/skills"


def check_opencode(binary):
    with tempfile.TemporaryDirectory() as directory:
        project = Path(directory) / "project"
        project.mkdir()
        env = {
            "HOME": directory,
            "PATH": os.defpath,
            "OPENCODE_CONFIG_DIR": str(Path(directory) / "custom config"),
            "OPENCODE_SERVER_PASSWORD": "agent-rules-fixture",
        }
        subprocess.run(["sh", ROOT / "install.sh", "--opencode"], env=env, check=True)
        with subprocess.Popen(
            [binary, "serve", "--hostname", "127.0.0.1", "--port", "0"],
            cwd=project, env=env, stdout=subprocess.PIPE, text=True,
        ) as server:
            try:
                with selectors.DefaultSelector() as selector:
                    selector.register(server.stdout, selectors.EVENT_READ)
                    if not selector.select(timeout=15):
                        raise RuntimeError("OpenCode did not announce its listening address")
                    announcement = server.stdout.readline().strip()
                prefix = "server listening on http://127.0.0.1:"
                if not announcement.startswith(prefix) or not announcement[len(prefix):].isdigit():
                    raise RuntimeError(f"Unexpected OpenCode startup output: {announcement!r}")
                address = announcement.removeprefix("server listening on ")
                auth = base64.b64encode(b"opencode:agent-rules-fixture").decode()

                def get(path):
                    request = Request(address + path, headers={"Authorization": "Basic " + auth})
                    with urlopen(request, timeout=10) as response:
                        return response.read().decode()

                sources = {file.parent.name: file for file in sorted(SKILLS.glob("*/SKILL.md"))}
                deadline = time.monotonic() + 15
                while True:
                    discovered = {skill["id"] for skill in json.loads(get("/api/skill"))["data"]}
                    missing = sources.keys() - discovered
                    if not missing:
                        break
                    if time.monotonic() >= deadline:
                        raise RuntimeError(f"OpenCode did not discover: {', '.join(sorted(missing))}")
                    time.sleep(0.1)

                for name, source in sources.items():
                    body = get(f"/api/experimental/skill/{name}/file/SKILL.md")
                    if body.strip() != source.read_text(encoding="utf-8").split("---", 2)[2].strip():
                        raise RuntimeError(f"OpenCode loaded unexpected content for {name}")
            finally:
                server.terminate()
                try:
                    server.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    server.kill()
    print("OpenCode discovered and loaded all six installed skills")


if __name__ == "__main__":
    binary = shutil.which(argv[1] if len(argv) > 1 else "opencode")
    if not binary:
        raise SystemExit("OpenCode v2.6.3 is required for this smoke test")
    check_opencode(str(Path(binary).resolve()))

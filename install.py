"""Install the runtime only. Never copy a checkout, credentials, history or editor settings."""

import argparse
import os
import shutil
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "skills/morning-read"
FILES = (
    "SKILL.md",
    "LICENSE",
    "scripts/morning.py",
    "scripts/delivery.py",
    "templates/OFL.txt",
    "templates/newsreader.woff2",
    "templates/reader.css",
    "templates/reader.js",
    "templates/reader.html",
    "examples/editions.json",
    "examples/science.json",
    "examples/technology.json",
    "references/setup.md",
    "references/sources.md",
    "references/delivery.md",
)


def install(host, confirm):
    home = Path.home()
    base = {
        "hermes": Path(os.environ.get("HERMES_HOME") or home / ".hermes") / "skills",
        "claude": Path(os.environ.get("CLAUDE_CONFIG_DIR") or home / ".claude")
        / "skills",
        "codex": home / ".agents/skills",
    }[host]
    target = base / "morning-read"
    print("Target:", target)
    if target.exists() or target.is_symlink():
        raise SystemExit(
            "Target exists. No changes. Move the old version aside only after checking it."
        )
    for name in FILES:
        f = ROOT / name
        if not f.is_file() or f.resolve() != f:
            raise SystemExit("Missing or redirected file: " + name)
    if not confirm:
        print("Preview only. Add --confirm to install.")
        return
    base.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=base) as tmp:
        dest = Path(tmp) / "morning-read"
        for name in FILES:
            (dest / name).parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(ROOT / name, dest / name)
            if (dest / name).read_bytes() != (ROOT / name).read_bytes():
                raise SystemExit("Copy mismatch: " + name)
        if target.exists() or target.is_symlink():
            raise SystemExit("Target changed; stopping")
        dest.rename(target)
    print("Installed. Start a new agent session and ask: Set up my morning read.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(
        description="Preview an agent install. No sign-in or scheduling."
    )
    p.add_argument("host", choices=["hermes", "claude", "codex"])
    p.add_argument("--confirm", action="store_true")
    a = p.parse_args()
    install(a.host, a.confirm)

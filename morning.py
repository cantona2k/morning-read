"""Run from the downloaded folder, without installing an agent skill."""

import runpy
from pathlib import Path

runpy.run_path(
    str(Path(__file__).resolve().parent / "skills/morning-read/scripts/morning.py"),
    run_name="__main__",
)

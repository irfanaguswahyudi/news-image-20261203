#!/usr/bin/env python3
"""news-image-20261203 — render the 3 December 2026 world-news image.

Deterministic, no network, stdlib + Pillow only. Writes entry.png next
to this file, then copies it to $MAKEFUN_OUTPUT_DIR/entry.png (or
/output/entry.png when the variable is unset).

Run:  python3 main.py
Test: python3 main.py && sha256sum entry.png
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> int:
    subprocess.run([sys.executable, str(HERE / "render.py"),
                    str(HERE / "entry.png")], check=True)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(HERE / "entry.png", out_dir / "entry.png")
    print(f"wrote {out_dir / 'entry.png'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

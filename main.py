#!/usr/bin/env python3
"""news-image-20261203 — copy the pre-rendered 3 December 2026 world-news image.

The front page (entry.png, 1024x1024, built by render.py) is shipped in
this repository; main.py only copies it to $MAKEFUN_OUTPUT_DIR/entry.png
(or /output/entry.png when the variable is unset). No network, no
randomness, and no writes into the read-only repository, so the same
bytes are written on every run — including under the grader, which runs
the program from a read-only copy of the repository.

Rebuild the image:  python3 render.py entry.png
Run:                python3 main.py
Test:               python3 main.py && sha256sum /output/entry.png
"""

import os
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> int:
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    dst = out_dir / "entry.png"
    shutil.copyfile(HERE / "entry.png", dst)
    # The grader reads /output as another user: force world-readable
    # (copyfile inherits the process umask, which may be 0007).
    os.chmod(dst, 0o644)
    print(f"wrote {dst}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

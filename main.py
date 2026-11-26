"""Entry point for make.fun news-image-20261126 deterministic infographic output."""

import os
import shutil
from pathlib import Path


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    src = base_dir / "entry.png"
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "out"))
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, out_dir / "entry.png")


if __name__ == "__main__":
    main()

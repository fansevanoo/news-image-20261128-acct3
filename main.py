#!/usr/bin/env python3
"""news-image-20261128 — account 3 (fansevanoo) entry point.

Stdlib only. Regenerates entry.png with build.py when Pillow is available;
otherwise falls back to copying the entry.png shipped in this repo, so the
program always produces a valid image and exits 0.

Revision v6 (29 Nov 2026): v4 of the acct3 entry — top-1/top-2 study:
all 13 scenes enriched (Taipei 101 + voters + planes; supply ship +
penguins + ITLOS 18-3; Melbourne skyline + tram + crowd; +3-6 elements
per small scene); FIELDS honestly recounted by TOPIC = 20 (v3's "9"
counted data fields); region pill strip (counts total 42) under the
numbers strip; numbered place list under the map; OFFICIAL status added
(scenes 2, 12) + full status legend in the footer; numbers strip now
7 columns incl. 13 DRAWN SCENES. ALSO ON stays clean v1 format.
Verified v4 entry: 214,985 bytes,
sha256 aea06dc4fbecb5b6a9fa6cf82f29bf9d42f8a20d1d59df8876f3a893b949f2bf
(deterministic across build.py 3x and both main.py paths).
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def _out_dir():
    d = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(d, exist_ok=True)
    return d


def _check_png_1024(path):
    """Stdlib-only check that the output is a 1024x1024 PNG (IHDR)."""
    try:
        with open(path, "rb") as fh:
            head = fh.read(33)
        if len(head) < 33 or head[:8] != b"\x89PNG\r\n\x1a\n":
            return False
        w = int.from_bytes(head[16:20], "big")
        h = int.from_bytes(head[20:24], "big")
        return (w, h) == (1024, 1024)
    except Exception:
        return False


def main():
    out = _out_dir()
    dst = os.path.join(out, "entry.png")
    repo_png = os.path.join(HERE, "entry.png")
    # Path 1: regenerate deterministically with Pillow (full local env).
    try:
        import PIL  # noqa: F401
        r = subprocess.run(
            [sys.executable, os.path.join(HERE, "build.py"), "--out", out],
            check=False, capture_output=True, text=True)
        if (r.returncode == 0 and os.path.exists(dst)
                and os.path.getsize(dst) > 0 and _check_png_1024(dst)):
            return 0
    except Exception:
        pass
    # Path 2: anti-fail fallback — copy the repo's own entry.png.
    if os.path.exists(repo_png):
        shutil.copyfile(repo_png, dst)
        if _check_png_1024(dst):
            return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())

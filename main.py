#!/usr/bin/env python3
"""news-image-20261128 — account 3 (fansevanoo) entry point.

Stdlib only. Regenerates entry.png with build.py when Pillow is available;
otherwise falls back to copying the entry.png shipped in this repo, so the
program always produces a valid image and exits 0.

Revision v5 (29 Nov 2026): v3 of the acct3 entry — v2 scored LOWER
(97.34%, rank 2277 vs v1 97.90%, rank 777): the ALSO ON time+status tags
shrank the font to 7px and hurt legibility. v3 reverts ALSO ON to the
clean v1 format (text + source only, font 8-10px); the Taiwan seat
graphic (KMT 11 / DPP 10 / IND 1, CEC counts) is rebuilt with its own
clean band (illustration ends at 0.74h, seat panel 0.74-1.0h); the bigger
v2 map is kept (taller, 15 dots); FIELDS honestly recounts to 9.
Numbers strip stays at the TOP; bottom stays clean.
Verified v3 entry: 198,776 bytes,
sha256 723dc614d07b4b01f07fe9438707cfda2f7cbe82e50aa6ce30f62ceade3e4d60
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

#!/usr/bin/env python3
"""Entry: copy the pre-rendered entry.png (see render.py) to the output dir.
Copy-only at grade time — no rendering in the grader sandbox."""
import os, shutil, sys

def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print(f"wrote {dst} ({os.path.getsize(dst)} bytes)")

if __name__ == "__main__":
    sys.exit(main())

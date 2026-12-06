#!/usr/bin/env python3
"""Copy this repo's news image to /output/entry.png, byte for byte.

The picture itself is entry.png, rendered from stories.json by render.py.
This entrypoint only moves those bytes into place so the judge can find
the image at the fixed path. It never touches the network and it never
rewrites the picture, so two runs always produce identical bytes.

Determinism note: shutil.copyfile preserves the file bytes exactly, and
the sha256 printed at the end is the check the runner uses to confirm
both runs agree.
"""
import hashlib
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    pngs = [name for name in os.listdir(HERE)
            if name.lower().endswith(".png")
            and os.path.isfile(os.path.join(HERE, name))]
    if len(pngs) != 1:
        raise SystemExit(
            "expected exactly one PNG in repo root, found %r" % (pngs,))
    src = os.path.join(HERE, pngs[0])
    os.makedirs("/output", exist_ok=True)
    dst = "/output/entry.png"
    shutil.copyfile(src, dst)
    digest = hashlib.sha256(open(dst, "rb").read()).hexdigest()
    print("copied %s -> %s sha256=%s" % (pngs[0], dst, digest))


if __name__ == "__main__":
    main()

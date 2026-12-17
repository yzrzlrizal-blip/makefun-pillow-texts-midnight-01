"""Publish the pillow's midnight text as /output/entry.txt.

Revision notes (v2): the first draft copied the file blindly. This version
validates the text against the competition gate (UTF-8, a single line of
1-140 characters ending with a period, not only whitespace) before writing,
writes atomically through a temporary file in the output directory, and
makes the result world-readable so the grader can always read it back.
"""

import os
import sys

MAX_CHARS = 140


def load_entry(path):
    with open(path, "rb") as handle:
        raw = handle.read()
    text = raw.decode("utf-8")
    line = text.rstrip("\n")
    if not line.strip():
        raise ValueError("entry is empty")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if len(line) > MAX_CHARS:
        raise ValueError("entry is %d chars, gate allows %d" % (len(line), MAX_CHARS))
    if not line.endswith("."):
        raise ValueError("entry must finish with a period")
    return raw


def publish(raw, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.txt")
    tmp = target + ".tmp"
    with open(tmp, "wb") as handle:
        handle.write(raw)
    os.chmod(tmp, 0o644)
    os.replace(tmp, target)
    os.chmod(target, 0o644)
    try:
        os.chmod(out_dir, 0o755)
    except OSError:
        pass


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    raw = load_entry(os.path.join(here, "entry.txt"))
    publish(raw, out_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main())

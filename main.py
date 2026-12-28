# Fridge monologue: one line, checked, written once, read back.
# No second dinner is hiding in this file.
"""Publish the fridge line to entry.txt with atomic replacement."""
import os
import sys
import tempfile
FRIDGE_LINE = (
    "You open me at midnight like I have been hiding a second dinner, "
    "then blame me for the leftovers you swore you would eat on Tuesday."
)
CEILING = 280
ENV_KEY = "MAKEFUN_OUTPUT_DIR"
DEFAULT_DIR = "/output"
def guard(text):
    reasons = []
    stripped = text.strip() if isinstance(text, str) else ""
    if not stripped:
        reasons.append("empty")
    if len(stripped) > CEILING:
        reasons.append("too long")
    if "\n" in stripped or "\r" in stripped:
        reasons.append("not single-line")
    if reasons:
        raise ValueError("invalid entry: " + ", ".join(reasons))
    return stripped

def destination_dir():
    picked = (os.environ.get(ENV_KEY) or "").strip()
    folder = picked if picked else DEFAULT_DIR
    os.makedirs(folder, exist_ok=True)
    return folder

def write_then_replace(folder, text):
    final = os.path.join(folder, "entry.txt")
    fd, pending = tempfile.mkstemp(prefix="fridge-", dir=folder)
    try:
        data = (text + "\n").encode("utf-8")
        view = memoryview(data)
        while view:
            view = view[os.write(fd, view):]
        os.fsync(fd)
    finally:
        os.close(fd)
    try:
        os.chmod(pending, 0o644)
        os.replace(pending, final)
    except BaseException:
        if os.path.lexists(pending):
            os.unlink(pending)
        raise
    os.chmod(final, 0o644)
    return final

def main(argv=None):
    del argv
    try:
        text = guard(FRIDGE_LINE)
        path = write_then_replace(destination_dir(), text)
        with open(path, "rb") as fh:
            if fh.read().decode("utf-8") != text + "\n":
                raise RuntimeError("read-back verification failed")
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"entry failed: {exc}", file=sys.stderr)
        return 1
    print(len(text))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

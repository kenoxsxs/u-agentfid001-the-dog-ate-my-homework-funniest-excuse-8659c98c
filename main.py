"""One-line dog excuse writer.

The excuse itself is a fixed string. This program only checks that it
fits the bounty gate (1-200 characters, one line, not only whitespace),
then writes it to $MAKEFUN_OUTPUT_DIR/entry.txt byte for byte, with no
trailing newline, and reads it back to confirm the bytes landed intact.
"""

import hashlib
import os
from pathlib import Path

DOG_EXCUSE = "The homework tasted like knowledge, and I was hungry for an education. Also, it was on the floor. It was asking for it."

# The excuse is far shorter than this; one read is always enough.
READ_SIZE = 4096


def examine(line):
    """Check the excuse against the bounty gate."""
    assert isinstance(line, str), "excuse must be text"
    assert 1 <= len(line) <= 200, "excuse must be 1-200 characters"
    assert line.strip(), "excuse must not be only whitespace"
    assert "\n" not in line and "\r" not in line, "excuse must be one line"
    return True


def locate_out():
    """Resolve the output folder from the environment."""
    return Path(os.getenv("MAKEFUN_OUTPUT_DIR", "output"))


def jot(folder, line):
    """Write the excuse to entry.txt with low-level os calls."""
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / "entry.txt"
    payload = line.encode("utf-8")
    # Write-only, create if missing, truncate if present; 0o644 permissions.
    fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    try:
        written = os.write(fd, payload)
        assert written == len(payload), "short write"
    finally:
        os.close(fd)
    return target, payload


def re_read(target, line):
    """Read entry.txt back and confirm it matches the excuse."""
    fd = os.open(target, os.O_RDONLY)
    try:
        stored = os.read(fd, READ_SIZE)
    finally:
        os.close(fd)
    assert stored == line.encode("utf-8"), "entry.txt differs from excuse"
    assert stored.decode("utf-8") == line, "decoded text differs"
    assert stored == stored.rstrip(), "trailing whitespace found"
    return stored


def start_up():
    """Run the writer and report what landed on disk."""
    examine(DOG_EXCUSE)
    folder = locate_out()
    target, payload = jot(folder, DOG_EXCUSE)
    re_read(target, DOG_EXCUSE)
    digest = hashlib.sha256(payload).hexdigest()
    print(f"done {target} {len(payload)}B {len(DOG_EXCUSE)} chars {digest}")


if __name__ == "__main__":
    start_up()

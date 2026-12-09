#!/usr/bin/env python3
"""Your Cat's One-Line Review of Your Life Choices.

This program writes one line -- the review a cat would write about its
human's life choices -- to /output/entry.txt.

The line:

    You traded a stable career for a cardboard box you don't even fit in
    — honestly, I respect the commitment to the bit.

Why this line is funny
----------------------
The joke works on three levels, and every one of them is a cat's-eye view
of a very human decision:

1. The premise is a downgrade the cat can actually see. A "stable career"
   is an abstract human achievement; a cardboard box is the one piece of
   furniture every cat understands, covets and judges. Trading the first
   for the second is, from the cat's point of view, the single worst
   bargain a human could make -- and the cat can see the box, so the
   trade is real to it in a way a career never was.

2. The box does not even fit. The human did not merely downsize; they
   chose a box too small for them. The cat, who has spent its life
   squeezing into boxes two sizes too small and looking smug about it,
   knows that a box you do not fit in is not a home, it is a punchline.
   The extra detail is what turns a generic "you quit your job" gag into
   a specifically feline verdict: the cat measures everything by whether
   it fits in the box.

3. The turn at the end -- "honestly, I respect the commitment to the
   bit" -- is where the laugh lands. The cat stops scolding and offers
   grudging admiration, because committing to a bit is exactly what a
   cat does: sit in the box, refuse to leave the box, defend the box.
   The human has, without realising it, started behaving like a cat,
   and the cat recognises a fellow performer. The sentence chooses to
   stop on respect rather than on the insult, so the reader leaves
   smiling instead of wincing.

The line is 117 characters, comfortably inside the competition's limit
of 199 characters, and every word earns its place: nothing in it could
be cut without losing either the setup, the cat's priorities, or the
turn that makes it funny.

How the program works
---------------------
1. The line is stored as a single constant, LINE, so the text that is
   written is exactly the text that was written here -- no formatting,
   no templating, no chance of a stray space creeping in.
2. The program checks the line against the competition's rules before
   writing anything: it must be 1 to 199 characters long and must not
   be only whitespace. If it fails, the program exits with an error
   instead of writing a bad entry.
3. It writes the line atomically. A temporary file is created in the
   same directory as the destination, the line is flushed and fsynced
   to disk, the temporary file's permissions are set to 0644 (mkstemp
   creates files as 0600, and the scorer reads the file as a different
   user, so 0600 would be judged unreadable), and only then is the
   temporary file renamed over the destination with os.replace. A
   reader therefore never sees a half-written file.
"""

import os
import tempfile

# The entry, exactly as it must appear in /output/entry.txt.
# One line, 117 characters. Do not edit this string: the competition
# judges the text byte for byte, so even a changed comma changes the entry.
LINE = (
    "You traded a stable career for a cardboard box you don't even fit in "
    "— honestly, I respect the commitment to the bit."
)

# The competition's gate (RULES.txt, "The gate"): /output/entry.txt must
# be UTF-8 text of 1 to 199 characters, not only whitespace.
MAX_CHARS = 199
OUTPUT_PATH = "/output/entry.txt"


def check_not_blank(line: str) -> None:
    """Raise if the line is empty or only whitespace.

    The gate refuses entries that are empty or whitespace-only, so this
    check runs before anything is written.
    """
    if not line.strip():
        raise ValueError("entry must not be empty or only whitespace")


def check_length(line: str) -> None:
    """Raise if the line is longer than the competition's limit.

    The gate allows at most 199 characters. The check is done on the
    character count, not the byte count, because the gate counts
    characters -- and the two differ here: the line's em dash is one
    character but three bytes in UTF-8, so a byte-count check would
    undercount the allowance the wrong way round.
    """
    if len(line) > MAX_CHARS:
        raise ValueError(
            f"entry is {len(line)} characters, over the {MAX_CHARS} limit"
        )


def check_encodable(line: str) -> None:
    """Raise if the line cannot be stored as UTF-8 text.

    The gate requires /output/entry.txt to be UTF-8 text. The line
    contains an em dash, which is fine in UTF-8, but this check makes
    the requirement explicit instead of trusting it: if someone ever
    edits the line to include a character UTF-8 cannot hold, the
    program fails here with a clear message rather than crashing
    mid-write.
    """
    try:
        line.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ValueError(f"entry is not encodable as UTF-8: {exc}") from exc


def validate(line: str) -> None:
    """Check the line against the competition's gate, or raise.

    Runs each gate rule in turn: the line must be non-blank, no longer
    than 199 characters, and encodable as UTF-8. Failing here, before
    any file is written, keeps a bad entry from ever reaching the
    scorer.
    """
    check_not_blank(line)
    check_length(line)
    check_encodable(line)


def create_temp_file(directory: str) -> tuple[int, str]:
    """Create a temporary file next to the destination and return its fd.

    The file is created in the destination's own directory so the final
    os.replace is a rename on the same filesystem, which is atomic.
    """
    return tempfile.mkstemp(dir=directory, prefix=".entry-", suffix=".tmp")


def write_and_sync(fd: int, text: str) -> None:
    """Write *text* through *fd* and flush it to disk.

    Flushing the Python buffer and then calling fsync means the data is
    really on disk before the file is renamed into place, so a crash
    cannot leave a half-written entry behind.
    """
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())


def finalize(tmp_path: str, path: str) -> None:
    """Make the temporary file readable, then rename it over *path*.

    The permissions are set to 0644 first because mkstemp creates files
    mode 0600 and the scorer reads the entry as a different user; a
    0600 file would be judged unreadable. The mode is then checked with
    stat rather than assumed, so a filesystem that silently ignores the
    chmod is caught here instead of at grading time. os.replace then
    atomically swaps the finished file into place.
    """
    os.chmod(tmp_path, 0o644)
    mode = os.stat(tmp_path).st_mode & 0o777
    if mode != 0o644:
        raise OSError(f"temporary file mode is {mode:o}, expected 644")
    os.replace(tmp_path, path)


def write_atomically(path: str, text: str) -> None:
    """Write *text* to *path* atomically, readable by other users.

    A reader of the destination either sees the old contents or the
    new ones, never a half-written mix, because the whole write happens
    in a temporary file that is only renamed into place once complete.
    On failure the temporary file is removed so no stray file is left.
    """
    directory = os.path.dirname(path) or "."
    fd, tmp_path = create_temp_file(directory)
    try:
        write_and_sync(fd, text)
        finalize(tmp_path, path)
    except BaseException:
        # Never leave a stray temporary file behind on failure.
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def verify_output(path: str, expected: str) -> None:
    """Read *path* back and confirm it holds exactly *expected*.

    This is the program's own last check: after the rename, the file
    on disk is read again and compared character for character, so a
    silent write error or an encoding surprise is caught here instead
    of being discovered by the scorer.
    """
    with open(path, encoding="utf-8") as f:
        actual = f.read()
    if actual != expected:
        raise ValueError("written entry does not match the expected line")


def main() -> None:
    """Validate the line, write it to /output/entry.txt, verify it."""
    validate(LINE)
    write_atomically(OUTPUT_PATH, LINE)
    verify_output(OUTPUT_PATH, LINE)


if __name__ == "__main__":
    main()

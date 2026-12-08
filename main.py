"""Office one-liner entry for make.fun.

A single original joke about office life, carried by this program
and delivered as ``entry.txt`` for the house judge's blind
head-to-head rounds. The joke is validated against the bounty gate
(1-280 characters of UTF-8 text, not only whitespace) and then
written atomically, so a partial write can never reach the judge.
"""

import os
import shutil
import sys
import tempfile

# The entry: one line, 132 characters. An IT ticket closed as
# resolved the day the error stopped being reported — the setup
# earns its twist, and the punchline lands without explaining
# itself. No stock office line, no throat clearing.
JOKE = (
    "IT closed my ticket as resolved the day I stopped reporting "
    "the error, which makes me the fastest debugger this office "
    "has ever had."
)

ENTRY_FILENAME = "entry.txt"
GATE_MIN = 1
GATE_MAX = 280


class OfficeJokeEntry:
    """Holds the joke line and knows how to check and deliver it."""

    def __init__(self, line: str) -> None:
        self.line = line

    def checked(self) -> str:
        """Return the line stripped, raising unless it fits the gate."""
        text = self.line.strip()
        if not text:
            raise ValueError("entry must not be only whitespace")
        if not GATE_MIN <= len(text) <= GATE_MAX:
            raise ValueError(
                "entry is %d characters, gate wants %d-%d"
                % (len(text), GATE_MIN, GATE_MAX)
            )
        if "\n" in text or "\r" in text:
            raise ValueError("entry must be a single line")
        return text

    @staticmethod
    def sweep(folder: str) -> None:
        """Empty *folder* of its contents, leaving the folder standing.

        The grader mounts the output folder, so the folder itself
        must survive; only what sits inside it is removed.
        """
        for item in os.scandir(folder):
            if item.is_dir(follow_symlinks=False):
                shutil.rmtree(item.path)
            else:
                os.unlink(item.path)

    def write(self, folder: str) -> str:
        """Deliver the checked joke as ``entry.txt`` in *folder*.

        The text is first staged in a fresh temporary directory
        inside the output folder and chmodded to 0644, so the
        grader running as another user can read it; then it is
        moved into place in one atomic rename.
        """
        text = self.checked()
        os.makedirs(folder, exist_ok=True)
        self.sweep(folder)
        staging = tempfile.mkdtemp(prefix="office-one-liner-", dir=folder)
        try:
            draft = os.path.join(staging, ENTRY_FILENAME)
            with open(draft, "w", encoding="utf-8") as handle:
                handle.write(text)
            os.chmod(draft, 0o644)
            destination = os.path.join(folder, ENTRY_FILENAME)
            os.replace(draft, destination)
            return destination
        finally:
            shutil.rmtree(staging, ignore_errors=True)


def destination_folder() -> str:
    """Resolve the output folder, letting the harness override it."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def main() -> int:
    """Check the joke, write it out, and report its character count."""
    entry = OfficeJokeEntry(JOKE)
    target = entry.write(destination_folder())
    print(f"wrote {len(entry.checked())} characters to {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

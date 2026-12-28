"""Template Method in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

from abc import ABC, abstractmethod


class Importer(ABC):
    def run(self, text: str) -> str:
        """The template method: the order of steps never changes."""
        rows = [row for row in self.parse(text) if self.is_valid(row)]
        self.after_import(len(rows))
        return f"saved {len(rows)} rows"

    @abstractmethod
    def parse(self, text: str) -> list[list[str]]:
        """Abstract step: every subclass must provide it."""

    def is_valid(self, row: list[str]) -> bool:
        """Step with a default that a subclass may change."""
        return bool(row[0])

    def after_import(self, count: int) -> None:
        """Hook: does nothing unless a subclass overrides it."""


class CsvImporter(Importer):
    def parse(self, text: str) -> list[list[str]]:
        return [line.split(",") for line in text.splitlines()]


class PipeImporter(Importer):
    def parse(self, text: str) -> list[list[str]]:
        return [line.split("|") for line in text.splitlines()]

    def is_valid(self, row: list[str]) -> bool:
        return super().is_valid(row) and len(row) == 2

    def after_import(self, count: int) -> None:
        print(f"  [hook] {count} rows imported")


def main() -> None:
    print("Demo 1: only the parsing differs")
    csv_text = "asha,30\n,99\nravi,25"
    print(f"  {CsvImporter().run(csv_text)}")

    print("\nDemo 2: a stricter check and a hook")
    pipe_text = "asha|30\nbroken\nravi|25"
    print(f"  {PipeImporter().run(pipe_text)}")

    print("\nDemo 3: a missing step is caught at creation")
    try:
        Importer()
    except TypeError as error:
        print(f"  {error}")


if __name__ == "__main__":
    main()

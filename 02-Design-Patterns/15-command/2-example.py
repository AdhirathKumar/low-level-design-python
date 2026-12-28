"""Command in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

from abc import ABC, abstractmethod


class Command(ABC):
    @abstractmethod
    def execute(self) -> None: ...

    @abstractmethod
    def undo(self) -> None: ...


# The receiver does the real work.
class Document:
    def __init__(self) -> None:
        self.title = "untitled"
        self.text = ""


class Append(Command):
    def __init__(self, document: Document, addition: str) -> None:
        self._document = document
        self._addition = addition

    def execute(self) -> None:
        self._document.text += self._addition

    def undo(self) -> None:
        self._document.text = self._document.text.removesuffix(self._addition)


class Rename(Command):
    def __init__(self, document: Document, title: str) -> None:
        self._document = document
        self._title = title
        self._previous = ""

    def execute(self) -> None:
        self._previous = self._document.title  # remember the old value now
        self._document.title = self._title

    def undo(self) -> None:
        self._document.title = self._previous


# The invoker keeps the history and knows nothing about documents.
class Editor:
    def __init__(self) -> None:
        self._done: list[Command] = []
        self._undone: list[Command] = []

    def run(self, command: Command) -> None:
        command.execute()
        self._done.append(command)
        self._undone.clear()

    def undo(self) -> None:
        if self._done:
            command = self._done.pop()
            command.undo()
            self._undone.append(command)

    def redo(self) -> None:
        if self._undone:
            command = self._undone.pop()
            command.execute()
            self._done.append(command)


def main() -> None:
    document, editor = Document(), Editor()

    def show(step: str) -> None:
        print(f"  {step:<14} title={document.title!r} text={document.text!r}")

    print("Demo 1: run, undo, redo")
    editor.run(Append(document, "Hello"))
    editor.run(Append(document, " world"))
    editor.run(Rename(document, "Greeting"))
    show("after 3 runs")
    editor.undo()
    editor.undo()
    show("undo twice")
    editor.redo()
    show("redo once")

    print("\nDemo 2: a new command clears the redo history")
    editor.run(Append(document, "!"))
    editor.redo()
    show("redo is a no-op")


if __name__ == "__main__":
    main()

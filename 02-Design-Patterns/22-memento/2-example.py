"""Memento in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

from collections import deque
from dataclasses import FrozenInstanceError, dataclass


# The memento: immutable.
@dataclass(frozen=True)
class EditorSnapshot:
    text: str
    cursor: int
    tags: tuple[str, ...]


# The originator: the only class that knows what the state means.
class Editor:
    def __init__(self) -> None:
        self.text = ""
        self.cursor = 0
        self._tags: list[str] = []

    def type(self, text: str) -> None:
        self.text = self.text[:self.cursor] + text + self.text[self.cursor:]
        self.cursor += len(text)

    def tag(self, name: str) -> None:
        self._tags.append(name)

    def save(self) -> EditorSnapshot:
        return EditorSnapshot(self.text, self.cursor, tuple(self._tags))

    def restore(self, snapshot: EditorSnapshot) -> None:
        self.text = snapshot.text
        self.cursor = snapshot.cursor
        self._tags = list(snapshot.tags)

    def __repr__(self) -> str:
        return f"text={self.text!r} cursor={self.cursor} tags={self._tags}"


# The caretaker: keeps the last few snapshots and never looks inside.
class History:
    def __init__(self, limit: int) -> None:
        self._snapshots: deque[EditorSnapshot] = deque(maxlen=limit)

    def push(self, snapshot: EditorSnapshot) -> None:
        self._snapshots.append(snapshot)

    def pop(self) -> EditorSnapshot | None:
        return self._snapshots.pop() if self._snapshots else None


def main() -> None:
    editor, history = Editor(), History(limit=2)

    print("Demo 1: save before each change, then undo")
    for word in ("one ", "two ", "three"):
        history.push(editor.save())
        editor.type(word)
        editor.tag(word.strip())
    print(f"  now:   {editor}")
    while (snapshot := history.pop()) is not None:
        editor.restore(snapshot)
        print(f"  undo:  {editor}")
    print("  the oldest snapshot was dropped: the limit is 2")

    print("\nDemo 2: a snapshot can't be edited")
    try:
        editor.save().text = "hacked"
    except FrozenInstanceError as error:
        print(f"  {error}")


if __name__ == "__main__":
    main()

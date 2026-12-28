"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

import copy
from collections import deque
from dataclasses import dataclass
from typing import Protocol


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. save() stores the live items list, so items picked up later appear in
#      the save.
#   2. load() puts the save's own dict and list into the game, so playing on
#      changes the save, and loading it again gives a different position.
#   3. SaveSlots changes the health inside the save. A caretaker only stores.
#   Fix: a frozen snapshot, with copies in both directions.
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class GameSnapshot:
    health: int
    items: tuple[str, ...]
    position: tuple[int, int]


class Game:
    def __init__(self) -> None:
        self.health = 100
        self.items: list[str] = []
        self.position = {"x": 0, "y": 0}

    def save(self) -> GameSnapshot:
        return GameSnapshot(self.health, tuple(self.items), (self.position["x"], self.position["y"]))

    def load(self, snapshot: GameSnapshot) -> None:
        self.health = snapshot.health
        self.items = list(snapshot.items)
        self.position = {"x": snapshot.position[0], "y": snapshot.position[1]}


# ---------------------------------------------------------------------------
# Exercise 2: a general undo manager
# ---------------------------------------------------------------------------
class Restorable(Protocol):
    def save(self) -> object: ...

    def restore(self, snapshot: object) -> None: ...


@dataclass(frozen=True)
class CanvasSnapshot:
    shapes: tuple[str, ...]
    background: str
    zoom: int


class Canvas:
    def __init__(self) -> None:
        self.shapes: list[str] = []
        self.background = "white"
        self.zoom = 1

    def save(self) -> CanvasSnapshot:
        return CanvasSnapshot(tuple(self.shapes), self.background, self.zoom)

    def restore(self, snapshot: CanvasSnapshot) -> None:
        self.shapes = list(snapshot.shapes)
        self.background = snapshot.background
        self.zoom = snapshot.zoom


class UndoManager:
    def __init__(self, target: Restorable, limit: int = 20) -> None:
        self._target = target
        self._stack: deque[object] = deque(maxlen=limit)

    def checkpoint(self) -> None:
        self._stack.append(self._target.save())

    def undo(self) -> None:
        if self._stack:
            self._target.restore(self._stack.pop())


# ---------------------------------------------------------------------------
# Exercise 3: versioned configuration
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Diff:
    added: frozenset[str]
    removed: frozenset[str]
    changed: frozenset[str]


class Config:
    def __init__(self) -> None:
        self._values: dict[str, object] = {}
        self._versions: list[tuple[str, dict[str, object]]] = []

    def set(self, key: str, value: object) -> None:
        self._values[key] = value

    def get(self, key: str) -> object:
        return self._values[key]

    def commit(self, message: str) -> int:
        # Values can be nested and mutable, so the copy must be deep.
        self._versions.append((message, copy.deepcopy(self._values)))
        return len(self._versions)

    def _version(self, number: int) -> dict[str, object]:
        if not 1 <= number <= len(self._versions):
            raise ValueError(f"no version {number}")
        return self._versions[number - 1][1]

    def rollback(self, number: int) -> int:
        self._values = copy.deepcopy(self._version(number))
        return self.commit(f"rollback to {number}")

    def diff(self, a: int, b: int) -> Diff:
        old, new = self._version(a), self._version(b)
        return Diff(
            added=frozenset(new.keys() - old.keys()),
            removed=frozenset(old.keys() - new.keys()),
            changed=frozenset(k for k in old.keys() & new.keys() if old[k] != new[k]),
        )


def main() -> None:
    print("Exercise 1: the save never changes")
    game = Game()
    game.items.append("key")
    save = game.save()
    game.items.append("sword")
    game.load(save)
    game.position["x"] = 9
    game.load(save)
    assert game.items == ["key"] and game.position == {"x": 0, "y": 0}
    print(f"  {save}")

    print("\nExercise 2: undo restores everything")
    canvas = Canvas()
    undo = UndoManager(canvas)
    undo.checkpoint()
    canvas.shapes.append("circle")
    canvas.zoom = 4
    undo.undo()
    undo.undo()
    assert canvas.shapes == [] and canvas.zoom == 1
    print(f"  {canvas.save()}")

    print("\nExercise 3: versions")
    config = Config()
    config.set("hosts", ["a"])
    config.set("port", 80)
    first = config.commit("initial")
    config.get("hosts").append("b")
    config.set("debug", True)
    second = config.commit("add host b")
    diff = config.diff(first, second)
    assert diff == Diff(frozenset({"debug"}), frozenset(), frozenset({"hosts"}))
    third = config.rollback(first)
    assert third == 3 and config.get("hosts") == ["a"]
    print(f"  changed: {set(diff.changed)}, after rollback: hosts={config.get('hosts')}, version {third}")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. The three roles?
   The originator owns the state and creates and restores snapshots. The
   memento is the immutable snapshot. The caretaker stores mementos and
   decides when to restore.

2. Why shouldn't the caretaker look inside?
   If it depends on the fields, it breaks whenever the state changes, and it
   could alter a snapshot. Keeping it ignorant means only the originator
   changes.

3. When Command instead?
   When the state is large and each action is easy to reverse, because a
   command stores only the difference. I'd also use it when I need a log of
   what the user did.

4. How do you control memory?
   Limit the number of snapshots, for example with deque(maxlen=n), share
   unchanged immutable parts, or store a full snapshot occasionally with
   small changes in between.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

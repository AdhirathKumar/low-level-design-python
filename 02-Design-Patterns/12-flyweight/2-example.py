"""Flyweight in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

import sys
from dataclasses import FrozenInstanceError, dataclass


# Steps 2 and 3: shared, immutable state plus a factory that reuses it.
@dataclass(frozen=True)
class TreeType:
    species: str
    colour: str
    texture: bytes


class TreeTypes:
    def __init__(self) -> None:
        self._types: dict[tuple[str, str], TreeType] = {}

    def get(self, species: str, colour: str) -> TreeType:
        key = (species, colour)
        if key not in self._types:
            self._types[key] = TreeType(species, colour, texture=bytes(100_000))
        return self._types[key]

    def __len__(self) -> int:
        return len(self._types)


class Tree:
    __slots__ = ("x", "y", "kind")

    def __init__(self, x: int, y: int, kind: TreeType) -> None:
        self.x = x
        self.y = y
        self.kind = kind


class PlainPoint:
    def __init__(self) -> None:
        self.x, self.y, self.kind = 0, 0, None


def main() -> None:
    print("Demo 1: many trees, few types")
    types = TreeTypes()
    species = ["oak", "pine", "birch"]
    forest = [Tree(i, i * 2, types.get(species[i % 3], "green")) for i in range(10_000)]
    texture = len(forest[0].kind.texture)
    print(f"  {len(forest)} trees share {len(types)} types")
    print(f"  textures: {len(types) * texture:,} bytes instead of {len(forest) * texture:,}")

    print("\nDemo 2: shared state can't be changed")
    try:
        forest[0].kind.colour = "red"
    except FrozenInstanceError as error:
        print(f"  blocked: {error}")

    print("\nDemo 3: __slots__ removes the per-object dict")
    print(f"  Tree has __dict__: {hasattr(forest[0], '__dict__')}")
    plain = PlainPoint()
    print(f"  plain object: {sys.getsizeof(plain) + sys.getsizeof(plain.__dict__)} bytes or more")
    print(f"  with slots:   {sys.getsizeof(forest[0])} bytes")


if __name__ == "__main__":
    main()

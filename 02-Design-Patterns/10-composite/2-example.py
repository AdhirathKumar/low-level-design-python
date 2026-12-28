"""Composite in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

from abc import ABC, abstractmethod
from collections.abc import Iterator


class Node(ABC):
    def __init__(self, name: str) -> None:
        self.name = name

    @abstractmethod
    def size(self) -> int: ...

    def walk(self) -> Iterator["Node"]:
        yield self


class File(Node):
    def __init__(self, name: str, size: int) -> None:
        super().__init__(name)
        self._size = size

    def size(self) -> int:
        return self._size


class Folder(Node):
    def __init__(self, name: str) -> None:
        super().__init__(name)
        self._children: list[Node] = []

    def add(self, *nodes: Node) -> "Folder":
        for node in nodes:
            if any(inner is self for inner in node.walk()):
                raise ValueError(f"{self.name} can't contain itself")
            self._children.append(node)
        return self

    def size(self) -> int:
        return sum(child.size() for child in self._children)

    def walk(self) -> Iterator[Node]:
        yield self
        for child in self._children:
            yield from child.walk()


def main() -> None:
    photos = Folder("photos").add(File("a.jpg", 300), File("b.jpg", 200))
    home = Folder("home").add(photos, File("notes.txt", 10))

    print("Demo 1: the same question for a file, a folder and a tree")
    for node in (File("one.txt", 5), photos, home):
        print(f"  {node.name}: {node.size()}")

    print("\nDemo 2: walk the whole tree")
    print(f"  {[node.name for node in home.walk()]}")

    print("\nDemo 3: a cycle is refused")
    try:
        photos.add(home)
    except ValueError as error:
        print(f"  blocked: {error}")


if __name__ == "__main__":
    main()

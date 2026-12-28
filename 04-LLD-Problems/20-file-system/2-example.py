"""File System in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

from abc import ABC, abstractmethod
from collections.abc import Callable, Iterator


class FileSystemError(Exception):
    pass


def split(path: str) -> list[str]:
    """'/a//b/../c' -> ['a', 'c']"""
    if not path.startswith("/"):
        raise FileSystemError(f"use an absolute path, not {path!r}")
    parts: list[str] = []
    for part in path.split("/"):
        if part == "..":
            if parts:
                parts.pop()
        elif part not in ("", "."):
            parts.append(part)
    return parts


class Node(ABC):
    def __init__(self, name: str) -> None:
        self.name = name
        self.parent: Folder | None = None

    @property
    @abstractmethod
    def size(self) -> int: ...

    @property
    def path(self) -> str:
        if self.parent is None:
            return "/"
        return self.parent.path.rstrip("/") + "/" + self.name

    def walk(self) -> Iterator["Node"]:
        yield self


class File(Node):
    def __init__(self, name: str) -> None:
        super().__init__(name)
        self.content = ""

    @property
    def size(self) -> int:
        return len(self.content.encode("utf-8"))


class Folder(Node):
    def __init__(self, name: str) -> None:
        super().__init__(name)
        self._children: dict[str, Node] = {}

    @property
    def size(self) -> int:
        return sum(child.size for child in self._children.values())

    def names(self) -> list[str]:
        return sorted(self._children)

    def child(self, name: str) -> Node | None:
        return self._children.get(name)

    def add(self, node: Node) -> None:
        if node.name in self._children:
            raise FileSystemError(f"{node.name} already exists in {self.path}")
        self._children[node.name] = node
        node.parent = self

    def remove(self, node: Node) -> None:
        del self._children[node.name]
        node.parent = None

    def walk(self) -> Iterator[Node]:
        yield self
        for name in self.names():
            yield from self._children[name].walk()


# Search conditions that can be combined with & | and ~.
class Condition:
    def __init__(self, test: Callable[[File], bool]) -> None:
        self.matches = test

    def __and__(self, other: "Condition") -> "Condition":
        return Condition(lambda file: self.matches(file) and other.matches(file))

    def __or__(self, other: "Condition") -> "Condition":
        return Condition(lambda file: self.matches(file) or other.matches(file))

    def __invert__(self) -> "Condition":
        return Condition(lambda file: not self.matches(file))


def extension(ending: str) -> Condition:
    return Condition(lambda file: file.name.endswith(ending))


def larger_than(size: int) -> Condition:
    return Condition(lambda file: file.size > size)


class FileSystem:
    def __init__(self) -> None:
        self._root = Folder("")

    def _find(self, parts: list[str]) -> Node:
        """Every operation starts here."""
        node: Node = self._root
        for part in parts:
            if not isinstance(node, Folder):
                raise FileSystemError(f"{node.path} is not a folder")
            child = node.child(part)
            if child is None:
                raise FileSystemError(f"no {part!r} in {node.path}")
            node = child
        return node

    def _folder(self, parts: list[str]) -> Folder:
        node = self._find(parts)
        if not isinstance(node, Folder):
            raise FileSystemError(f"{node.path} is not a folder")
        return node

    def _file(self, path: str) -> File:
        node = self._find(split(path))
        if not isinstance(node, File):
            raise FileSystemError(f"{node.path} is not a file")
        return node

    @staticmethod
    def _target(path: str) -> tuple[list[str], str]:
        parts = split(path)
        if not parts:
            raise FileSystemError("not possible for the root folder")
        return parts[:-1], parts[-1]

    def mkdir(self, path: str) -> None:
        node = self._root
        for part in split(path):
            child = node.child(part)
            if child is None:
                child = Folder(part)
                node.add(child)
            elif not isinstance(child, Folder):
                raise FileSystemError(f"{child.path} is not a folder")
            node = child

    def write(self, path: str, content: str, append: bool = False) -> None:
        parent_parts, name = self._target(path)
        parent = self._folder(parent_parts)
        if parent.child(name) is None:
            parent.add(File(name))
        file = self._file(path)
        file.content = file.content + content if append else content

    def read(self, path: str) -> str:
        return self._file(path).content

    def list_folder(self, path: str) -> list[str]:
        return self._folder(split(path)).names()

    def size(self, path: str) -> int:
        return self._find(split(path)).size

    def delete(self, path: str) -> None:
        parent_parts, name = self._target(path)
        node = self._find([*parent_parts, name])
        node.parent.remove(node)

    def move(self, source: str, target: str) -> None:
        source_parts = [*self._target(source)[0], self._target(source)[1]]
        parent_parts, name = self._target(target)
        node, new_parent = self._find(source_parts), self._folder(parent_parts)
        if parent_parts[:len(source_parts)] == source_parts:  # parts, not text
            raise FileSystemError("can't move a folder into itself")
        if new_parent.child(name) is not None:
            raise FileSystemError(f"{target} already exists")
        node.parent.remove(node)
        node.name = name
        new_parent.add(node)

    def find(self, path: str, condition: Condition) -> list[str]:
        nodes = self._find(split(path)).walk()
        return [node.path for node in nodes if isinstance(node, File) and condition.matches(node)]


def main() -> None:
    fs = FileSystem()
    fs.mkdir("/home/asha/logs")
    fs.write("/home/asha/notes.txt", "hello")
    fs.write("/home/asha/notes.txt", " world", append=True)
    fs.write("/home/asha/logs/app.log", "x" * 500)
    fs.write("/home/asha/logs/old.log", "x" * 20)

    print("Demo 1: paths, contents and sizes")
    print(f"  {fs.list_folder('/home/asha')}, {fs.read('/home/./asha//logs/../notes.txt')!r}, {fs.size('/')} bytes")

    print("\nDemo 2: combined search conditions")
    print(f"  large logs: {fs.find('/', extension('.log') & larger_than(100))}")
    print(f"  not logs:   {fs.find('/', ~extension('.log'))}")

    print("\nDemo 3: moving, and what's refused")
    fs.move("/home/asha/logs", "/archive")
    print(f"  {fs.list_folder('/')}, {fs.size('/home')} bytes left in /home")
    for label, action in (
        ("folder into itself", lambda: fs.move("/home", "/home/asha/home")),
        ("path through a file", lambda: fs.read("/home/asha/notes.txt/x")),
        ("missing file", lambda: fs.read("/home/ravi")),
        ("delete the root", lambda: fs.delete("/")),
        ("existing target", lambda: fs.move("/archive", "/home")),
    ):
        try:
            action()
        except FileSystemError as error:
            print(f"  {label}: {error}")


if __name__ == "__main__":
    main()

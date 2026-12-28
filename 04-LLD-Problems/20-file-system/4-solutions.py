"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

import random
import shlex
from collections.abc import Callable
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. startswith("/a") also matches "/ab", in list, move and size.
#   2. list() returns everything below, not only the direct children.
#   3. delete("/a") leaves "/a/x/y" behind without a parent folder.
#   4. replace() changes every occurrence: moving "/a" to "/b" turns
#      "/a/data/a" into "/b/data/b".
#   5. write() doesn't check that the parent folder exists, or that the path
#      isn't a folder. mkdir() over a file deletes its content.
#   6. size() crashes on folders: len(None).
#   The example uses a tree, which avoids all of this. If the flat dict stays,
#   compare whole parts:
# ---------------------------------------------------------------------------
def is_below(path: str, folder: str) -> bool:
    return path.startswith(folder.rstrip("/") + "/") and path != folder


def children(paths: list[str], folder: str) -> list[str]:
    start = folder.rstrip("/") + "/"
    return [p for p in paths if is_below(p, folder) and "/" not in p[len(start):]]


def moved(path: str, source: str, target: str) -> str:
    return target + path[len(source):] if path == source or is_below(path, source) else path


# ---------------------------------------------------------------------------
# Exercise 2: conditions, and a small language for them
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class FileInfo:
    name: str
    size: int
    day: int
    owner: str


class Condition:
    def __init__(self, test: Callable[[FileInfo], bool]) -> None:
        self._test = test

    def __call__(self, file: FileInfo) -> bool:
        return self._test(file)

    def __and__(self, other: "Condition") -> "Condition":
        return Condition(lambda file: self(file) and other(file))

    def __or__(self, other: "Condition") -> "Condition":
        return Condition(lambda file: self(file) or other(file))

    def __invert__(self) -> "Condition":
        return Condition(lambda file: not self(file))


TEXT_RULES: dict[str, Callable[[str], Condition]] = {
    "name:": lambda value: Condition(lambda f: value.lower() in f.name.lower()),
    "ext:": lambda value: Condition(lambda f: f.name.endswith(value)),
    "owner:": lambda value: Condition(lambda f: f.owner == value),
    "size>": lambda value: Condition(lambda f, n=int(value): f.size > n),
    "size<": lambda value: Condition(lambda f, n=int(value): f.size < n),
    "day>": lambda value: Condition(lambda f, n=int(value): f.day > n),
}


def parse(text: str) -> Condition:
    result = Condition(lambda file: True)
    for word in shlex.split(text):  # keeps "quoted names" together
        negated, rule = word.startswith("-"), word.removeprefix("-")
        start = next((s for s in TEXT_RULES if rule.startswith(s)), None)
        if start is None:
            raise ValueError(f"don't understand {word!r}; use one of {', '.join(TEXT_RULES)}")
        try:
            condition = TEXT_RULES[start](rule.removeprefix(start))
        except ValueError:
            raise ValueError(f"{word!r} needs a number") from None
        result = result & (~condition if negated else condition)
    return result


def search(
    files: list[FileInfo], condition: Condition,
    order: Callable[[FileInfo], object] | None = None, limit: int | None = None,
) -> list[FileInfo]:
    found = [file for file in files if condition(file)]
    return (sorted(found, key=order) if order else found)[:limit]


# ---------------------------------------------------------------------------
# Exercise 3: stored sizes and limits
# ---------------------------------------------------------------------------
class LimitExceeded(Exception):
    pass


class Node:
    def __init__(self, name: str) -> None:
        self.name = name
        self.parent: Folder | None = None
        self.size = 0

    def ancestors(self) -> "list[Folder]":
        result, folder = [], self.parent
        while folder is not None:
            result.append(folder)
            folder = folder.parent
        return result


class Folder(Node):
    def __init__(self, name: str, limit: int | None = None) -> None:
        super().__init__(name)
        self.limit = limit
        self.children: dict[str, Node] = {}


class File(Node):
    def __init__(self, name: str, size: int) -> None:
        super().__init__(name)
        self.size = size


def _grow(folders: list[Folder], amount: int) -> None:
    """Check all the folders, then change all of them."""
    for folder in folders:
        if folder.limit is not None and amount > 0 and folder.size + amount > folder.limit:
            raise LimitExceeded(f"{folder.name} allows {folder.limit}, needs {folder.size + amount}")
    for folder in folders:
        folder.size += amount


def add(parent: Folder, node: Node) -> None:
    if node.name in parent.children:
        raise ValueError(f"{node.name} already exists")
    _grow([parent, *parent.ancestors()], node.size)
    parent.children[node.name] = node
    node.parent = parent


def resize(file: File, size: int) -> None:
    _grow(file.ancestors(), size - file.size)
    file.size = size


def remove(node: Node) -> None:
    _grow(node.ancestors(), -node.size)
    del node.parent.children[node.name]
    node.parent = None


def move(node: Node, target: Folder) -> None:
    new = [target, *target.ancestors()]
    if node in new:
        raise ValueError("can't move a folder into itself")
    if node.name in target.children:
        raise ValueError(f"{node.name} already exists")
    old = node.ancestors()
    # Folders above both places keep their size.
    _grow([folder for folder in new if folder not in old], node.size)
    _grow([folder for folder in old if folder not in new], -node.size)
    del node.parent.children[node.name]
    target.children[node.name] = node
    node.parent = target


def check(node: Node) -> int:
    if isinstance(node, Folder):
        real = sum(check(child) for child in node.children.values())
        assert real == node.size, f"{node.name}: stored {node.size}, real {real}"
        assert node.limit is None or real <= node.limit
    return node.size


def main() -> None:
    print("Exercise 1: whole parts, not text")
    paths = ["/", "/a", "/ab", "/a/x", "/a/x/y", "/a/data", "/a/data/a"]
    assert children(paths, "/a") == ["/a/x", "/a/data"] and children(paths, "/") == ["/a", "/ab"]
    print(f"  {[moved(path, '/a', '/b') for path in paths]}")

    print("\nExercise 2: conditions from text")
    files = [
        FileInfo("app.log", 500, 3, "asha"), FileInfo("old.log", 900, 1, "ravi"),
        FileInfo("tiny.log", 10, 4, "asha"), FileInfo("My Notes.txt", 200, 5, "asha"),
    ]
    assert [f.name for f in search(files, parse("ext:.log size>100 -owner:ravi"))] == ["app.log"]
    either = parse("name:'my notes'") | parse("size>800")
    print(f"  {[f.name for f in search(files, either, order=lambda f: -f.size, limit=2)]}")
    for text in ("colour:red", "size>big"):
        try:
            parse(text)
        except ValueError as error:
            print(f"  {error}")

    print("\nExercise 3: storage limits")
    root = Folder("root")
    team, one, two = Folder("team", limit=100), Folder("one"), Folder("two", limit=60)
    add(root, team)
    add(team, one)
    add(team, two)
    report = File("report", 70)
    add(one, report)
    for label, action in (
        ("add 40", lambda: add(one, File("big", 40))),
        ("move report to two", lambda: move(report, two)),
    ):
        try:
            action()
        except LimitExceeded as error:
            print(f"  {label}: {error}")
    resize(report, 60)
    move(report, two)  # the team's size doesn't change
    assert (team.size, one.size, two.size) == (60, 0, 60)

    rng, folders, items = random.Random(4), [root, team, one, two], [report]
    done = refused = 0
    for number in range(500):
        try:
            kind = rng.choice(["add", "resize", "move", "remove"])
            if kind == "add" or not items:
                item = File(f"f{number}", rng.randint(1, 30))
                add(rng.choice(folders), item)
                items.append(item)
            elif kind == "resize":
                resize(rng.choice(items), rng.randint(1, 50))
            elif kind == "move":
                move(rng.choice([*items, one, two]), rng.choice(folders))
            else:
                remove(items.pop(rng.randrange(len(items))))
            done += 1
        except (LimitExceeded, ValueError):
            refused += 1
        check(root)
    print(f"  500 random operations: {done} done, {refused} refused, sizes always right")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. Which pattern?
   Composite. Files and folders share an interface, and a folder contains
   nodes of either kind. Size, search and listing work the same for one file
   and for a whole tree.

2. What can go wrong with move?
   Moving a folder into one of its own subfolders would cut it off from the
   root. The target may exist already. With path texts, "/a" and "/ab" get
   mixed up. So I compare path parts, and check everything first.

3. Calculate or store sizes?
   Calculate first: it's simple and can't be wrong. If folder sizes are read
   often in large trees, store them and pass each change up to the parents,
   and have a check that finds differences.

4. Permissions?
   Each node gets an owner and rights. The method that walks a path checks
   the right to enter each folder, and each operation checks its own right
   on the target. A protection proxy around the facade works too.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

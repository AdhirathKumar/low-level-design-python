"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

import copy
import itertools


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. clone() is shallow, so every document shares one sections list with
#      the template.
#   2. The id is copied too, so documents have duplicate ids.
#   3. new() without a title returns the template itself, not a copy.
# ---------------------------------------------------------------------------
_ids = itertools.count(1)


class Document:
    def __init__(self, title: str, sections: list[str]) -> None:
        self.id = next(_ids)
        self.title = title
        self.sections = list(sections)

    def clone(self) -> "Document":
        return Document(self.title, self.sections)  # new id, new list


class Templates:
    def __init__(self) -> None:
        self._items: dict[str, Document] = {}

    def add(self, key: str, document: Document) -> None:
        self._items[key] = document.clone()

    def new(self, key: str, title: str | None = None) -> Document:
        document = self._items[key].clone()
        if title is not None:
            document.title = title
        return document


# ---------------------------------------------------------------------------
# Exercise 2: load once, clone per move
# ---------------------------------------------------------------------------
class Board:
    loads = 0

    def __init__(self) -> None:
        Board.loads += 1
        self.cells = [["." for _ in range(3)] for _ in range(3)]

    def clone(self) -> "Board":
        return copy.deepcopy(self)  # doesn't call __init__, so nothing reloads


def try_moves(moves: list[tuple[int, int]]) -> list[Board]:
    original = Board()
    results = []
    for row, col in moves:
        board = original.clone()
        board.cells[row][col] = "X"
        results.append(board)
    return results


# ---------------------------------------------------------------------------
# Exercise 3: server presets
# ---------------------------------------------------------------------------
class ServerConfig:
    def __init__(self, name: str, cpu: int, tags: list[str], client: object) -> None:
        self.name = name
        self.cpu = cpu
        self.tags = list(tags)
        self.client = client

    def clone(self, **changes: object) -> "ServerConfig":
        fields = {"name": self.name, "cpu": self.cpu, "tags": self.tags, "client": self.client}
        unknown = changes.keys() - fields.keys()
        if unknown:
            raise TypeError(f"unknown fields: {sorted(unknown)}")
        # The constructor copies tags and shares client: exactly what we want.
        return ServerConfig(**{**fields, **changes})


class Presets:
    def __init__(self) -> None:
        self._configs: dict[str, ServerConfig] = {}

    def save(self, key: str, config: ServerConfig) -> None:
        self._configs[key] = config.clone()

    def create(self, key: str, **changes: object) -> ServerConfig:
        if key not in self._configs:
            raise KeyError(f"no preset called {key!r}")
        return self._configs[key].clone(**changes)


def main() -> None:
    print("Exercise 1: independent documents")
    templates = Templates()
    templates.add("invoice", Document("Invoice", ["header"]))
    first, second = templates.new("invoice"), templates.new("invoice", "March")
    first.sections.append("notes")
    assert second.sections == ["header"] and first.id != second.id
    assert templates.new("invoice").sections == ["header"]
    print(f"  ids {first.id} and {second.id}, second sections {second.sections}")

    print("\nExercise 2: one load, many boards")
    boards = try_moves([(0, 0), (1, 1), (2, 2)])
    assert Board.loads == 1 and boards[0].cells[1][1] == "."
    print(f"  loads={Board.loads}, boards={len(boards)}")

    print("\nExercise 3: presets")
    client = object()
    config = ServerConfig("web", 4, ["prod"], client)
    presets = Presets()
    presets.save("web", config)
    config.tags.append("changed later")
    web2 = presets.create("web", name="web-2", cpu=8)
    assert web2.tags == ["prod"] and web2.client is client
    print(f"  {web2.name} cpu={web2.cpu} tags={web2.tags}")
    try:
        presets.create("web", ram=16)
    except TypeError as error:
        print(f"  ram=16: blocked ({error})")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. Shallow vs deep copy?
   A shallow copy makes a new outer object whose fields point at the same
   nested objects. A deep copy also copies the nested objects. Shallow is
   safe only when the nested parts never change.

2. When is Prototype better than the constructor?
   When creation is expensive, when a fully configured example already
   exists, or when variants should be data rather than classes. If the
   constructor is cheap and simple, use it.

3. What shouldn't be copied?
   Identity, such as ids and created times, and shared resources, such as
   locks, clients and connections. Clones need new identities and should
   usually share the resources.

4. Why clone on the way in and on the way out?
   On the way in, so the caller can't change the preset through the object
   they saved. On the way out, so a user of the preset can't change it for
   everyone else.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

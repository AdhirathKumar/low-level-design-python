"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

from collections.abc import Iterator


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. push_back() never sets node.prev, so walking backwards stops at once,
#      and remove() treats every node as the first.
#   2. push_front() crashes on an empty list, and wouldn't set the tail.
#   3. remove() doesn't update tail when the last node is removed.
#   4. remove() doesn't reduce size.
#   With sentinels there are no first or last special cases left to forget.
# ---------------------------------------------------------------------------
class Node:
    __slots__ = ("value", "prev", "next")

    def __init__(self, value: object = None) -> None:
        self.value = value
        self.prev: Node | None = None
        self.next: Node | None = None


class LinkedList:
    def __init__(self) -> None:
        self._head, self._tail = Node(), Node()
        self._head.next, self._tail.prev = self._tail, self._head
        self._size = 0

    def _insert_after(self, node: Node, value: object) -> Node:
        new = Node(value)
        new.prev, new.next = node, node.next
        node.next.prev = new
        node.next = new
        self._size += 1
        return new

    def push_back(self, value: object) -> Node:
        return self._insert_after(self._tail.prev, value)

    def push_front(self, value: object) -> Node:
        return self._insert_after(self._head, value)

    def remove(self, node: Node) -> None:
        node.prev.next, node.next.prev = node.next, node.prev
        node.prev = node.next = None
        self._size -= 1

    def __len__(self) -> int:
        return self._size

    def __iter__(self) -> Iterator[object]:
        node = self._head.next
        while node is not self._tail:
            yield node.value
            node = node.next

    def __reversed__(self) -> Iterator[object]:
        node = self._tail.prev
        while node is not self._head:
            yield node.value
            node = node.prev


# ---------------------------------------------------------------------------
# Exercise 2: a circular playlist with one sentinel. The sentinel sits between
# the last song and the first, and next() steps over it.
# ---------------------------------------------------------------------------
class Playlist:
    def __init__(self) -> None:
        self._end = Node()
        self._end.prev = self._end.next = self._end
        self._nodes: dict[str, Node] = {}
        self._current = self._end

    @property
    def current(self) -> str | None:
        return self._current.value

    def _insert_after(self, node: Node, song: str) -> None:
        if song in self._nodes:
            raise ValueError(f"{song} is already in the playlist")
        new = Node(song)
        new.prev, new.next = node, node.next
        node.next.prev = new
        node.next = new
        self._nodes[song] = new
        if self._current is self._end:
            self._current = new

    def add(self, song: str) -> None:
        self._insert_after(self._end.prev, song)

    def play_next(self, song: str) -> None:
        self._insert_after(self._current, song)

    def next(self) -> str | None:
        self._current = self._step(self._current, "next")
        return self.current

    def previous(self) -> str | None:
        self._current = self._step(self._current, "prev")
        return self.current

    def _step(self, node: Node, direction: str) -> Node:
        node = getattr(node, direction)
        return getattr(node, direction) if node is self._end else node

    def remove(self, song: str) -> None:
        node = self._nodes.pop(song)
        if node is self._current:
            following = self._step(node, "next")
            self._current = self._end if following is node else following
        node.prev.next, node.next.prev = node.next, node.prev


# ---------------------------------------------------------------------------
# Exercise 3: browser history
# ---------------------------------------------------------------------------
class History:
    def __init__(self, home: str, limit: int = 50) -> None:
        if limit < 1:
            raise ValueError("limit must be at least 1")
        self._limit = limit
        self._first = self._current = Node(home)
        self._count = 1  # pages from the first one up to the current one

    @property
    def current(self) -> str:
        return self._current.value

    def visit(self, url: str) -> None:
        page = Node(url)
        page.prev = self._current
        self._current.next = page  # the old forward chain is no longer reachable
        self._current = page
        self._count += 1
        if self._count > self._limit:
            self._first = self._first.next
            self._first.prev = None
            self._count -= 1

    def back(self, steps: int = 1) -> str:
        while steps > 0 and self._current.prev is not None:
            self._current = self._current.prev
            self._count -= 1
            steps -= 1
        return self.current

    def forward(self, steps: int = 1) -> str:
        while steps > 0 and self._current.next is not None:
            self._current = self._current.next
            self._count += 1
            steps -= 1
        return self.current


def main() -> None:
    print("Exercise 1: links in both directions")
    items = LinkedList()
    items.push_front("b")
    items.push_front("a")
    last = items.push_back("c")
    assert list(reversed(items)) == ["c", "b", "a"]
    items.remove(last)
    assert len(items) == 2 and list(reversed(items)) == ["b", "a"]
    print(f"  {list(items)}")

    print("\nExercise 2: playlist")
    playlist = Playlist()
    for song in ("one", "two", "three"):
        playlist.add(song)
    playlist.play_next("one and a half")
    order = [playlist.current] + [playlist.next() for _ in range(4)]
    assert order == ["one", "one and a half", "two", "three", "one"]
    assert playlist.previous() == "three"
    playlist.remove("three")
    assert playlist.current == "one"
    for song in ("one", "one and a half", "two"):
        playlist.remove(song)
    assert playlist.current is None and playlist.next() is None
    playlist.add("new")
    print(f"  {order}; after emptying: {playlist.current}")

    print("\nExercise 3: browser history")
    history = History("home", limit=3)
    for url in ("a", "b", "c"):
        history.visit(url)
    assert history.back(10) == "a"
    assert history.forward() == "b"
    history.visit("d")
    assert history.forward(5) == "d" and history.back(1) == "b"
    print(f"  current: {history.current}")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. When is it better than a list?
   When I often remove or move items in the middle and already hold a
   reference to the node: that's O(1) instead of O(n). For access by position
   or simple appending, a list is better and uses less memory.

2. Why "doubly"?
   To remove a node you must change its previous neighbour. A singly linked
   node doesn't know it, so you'd have to walk from the start.

3. What are sentinel nodes?
   Dummy nodes at the ends that hold no data. Every real node then always has
   two neighbours, so inserting and removing need no special cases for an
   empty list or the ends.

4. Why does LRU need both?
   The dict finds an entry by key in O(1) but doesn't track use. The list
   keeps the order of use and can move a known node in O(1), but can't
   search. The dict stores key to node, which connects them.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

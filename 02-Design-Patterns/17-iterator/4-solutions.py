"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

from collections import deque
from collections.abc import Callable, Iterator
from itertools import islice


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. It returns None instead of raising StopIteration, so a for loop never
#      ends.
#   2. __iter__ returns self and the position lives on the range, so a second
#      loop starts where the first stopped, and nested loops interfere.
#   3. >= leaves out the end value, but Range(1, 3) should include 3.
# ---------------------------------------------------------------------------
class Range:
    def __init__(self, start: int, end: int) -> None:
        self._start = start
        self._end = end

    def __iter__(self) -> Iterator[int]:
        current = self._start  # local, so each loop has its own position
        while current <= self._end:
            yield current
            current += 1


# ---------------------------------------------------------------------------
# Exercise 2: a paged collection
# ---------------------------------------------------------------------------
def fetch_page(number: int) -> list[str]:
    pages = {1: ["a", "b"], 2: ["c", "d"], 3: ["e"]}
    return pages.get(number, [])


class PagedItems:
    def __init__(self, fetch: Callable[[int], list[str]]) -> None:
        self._fetch = fetch

    def __iter__(self) -> Iterator[str]:
        page = 1
        while items := self._fetch(page):
            yield from items
            page += 1


def count_items(items: PagedItems) -> int:
    return sum(1 for _ in items)


def find_item(items: PagedItems, wanted: str) -> bool:
    return wanted in items  # stops as soon as it's found


# ---------------------------------------------------------------------------
# Exercise 3: binary search tree
# ---------------------------------------------------------------------------
class Node:
    def __init__(self, value: int) -> None:
        self.value = value
        self.left: Node | None = None
        self.right: Node | None = None


class Tree:
    def __init__(self) -> None:
        self._root: Node | None = None
        self._size = 0

    def insert(self, value: int) -> None:
        if self._root is None:
            self._root = Node(value)
            self._size = 1
            return
        node = self._root
        while value != node.value:
            side = "left" if value < node.value else "right"
            child = getattr(node, side)
            if child is None:
                setattr(node, side, Node(value))
                self._size += 1
                return
            node = child

    def __len__(self) -> int:
        return self._size

    def __contains__(self, value: int) -> bool:
        node = self._root
        while node is not None and node.value != value:
            node = node.left if value < node.value else node.right
        return node is not None

    def __iter__(self) -> Iterator[int]:
        yield from self._in_order(self._root)

    def _in_order(self, node: Node | None) -> Iterator[int]:
        if node is not None:
            yield from self._in_order(node.left)
            yield node.value
            yield from self._in_order(node.right)

    def descending(self) -> Iterator[int]:
        # An explicit stack: go right as far as possible, then step left.
        stack: list[Node] = []
        node = self._root
        while stack or node is not None:
            while node is not None:
                stack.append(node)
                node = node.right
            node = stack.pop()
            yield node.value
            node = node.left

    def breadth_first(self) -> Iterator[int]:
        queue = deque([self._root] if self._root else [])
        while queue:
            node = queue.popleft()
            yield node.value
            queue.extend(child for child in (node.left, node.right) if child is not None)


def main() -> None:
    print("Exercise 1: loop as often as you like")
    numbers = Range(1, 3)
    assert list(numbers) == list(numbers) == [1, 2, 3]
    print(f"  nested: {[(a, b) for a in numbers for b in numbers][:4]}...")

    print("\nExercise 2: paging in one place")
    fetched: list[int] = []

    def recording_fetch(page: int) -> list[str]:
        fetched.append(page)
        return fetch_page(page)

    items = PagedItems(recording_fetch)
    assert find_item(items, "a") and fetched == [1]
    print(f"  {count_items(items)} items; finding 'a' fetched only page 1")

    print("\nExercise 3: one tree, three walks")
    tree = Tree()
    for value in (5, 2, 8, 1, 9, 5):
        tree.insert(value)
    assert len(tree) == 5 and 8 in tree and 7 not in tree
    print(f"  sorted {list(tree)}, levels {list(tree.breadth_first())}, down {list(tree.descending())}")
    assert list(islice(tree.descending(), 1)) == [9]


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. Iterable vs iterator?
   An iterable can give you an iterator, through __iter__. An iterator
   remembers a position and gives the next item, through __next__. A list is
   iterable many times; an iterator is used up after one pass.

2. What does yield do?
   It hands a value to the caller and pauses the function, keeping its local
   variables. The next call continues from there. A function with yield
   returns a generator, which is an iterator.

3. Why not return a list?
   An iterator produces items on demand. It uses little memory, can stop
   early without doing the rest of the work, can be endless, and hides how
   the data is stored.

4. What goes wrong when changing a list in a loop?
   The loop tracks an index. Removing an item shifts the rest, so the next one
   is skipped. Loop over a copy, or build a new list.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

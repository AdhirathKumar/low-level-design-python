"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

from collections import deque
from collections.abc import Iterator


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. waiting=[] is one list shared by every call centre.
#   2. > allows one caller too many; it should be >=.
#   3. answer() uses pop(), which takes the newest caller. It should take the
#      oldest, with deque.popleft().
#   4. hang_up() removes from the list while looping over it, so the second of
#      two neighbouring entries is skipped.
#   Also: position() counts from 0, which reads oddly to a caller.
# ---------------------------------------------------------------------------
class CallCentre:
    def __init__(self, limit: int) -> None:
        self._limit = limit
        self._waiting: deque[str] = deque()

    def call(self, name: str) -> bool:
        if len(self._waiting) >= self._limit:
            return False
        self._waiting.append(name)
        return True

    def answer(self) -> str:
        if not self._waiting:
            raise IndexError("no calls waiting")
        return self._waiting.popleft()

    def position(self, name: str) -> int:
        return self._waiting.index(name) + 1

    def hang_up(self, name: str) -> None:
        self._waiting = deque(caller for caller in self._waiting if caller != name)


# ---------------------------------------------------------------------------
# Exercise 2: our own stack, and a proper queue
# ---------------------------------------------------------------------------
def folder_sizes(folder: dict) -> int:
    total, stack = 0, [folder]
    while stack:
        current = stack.pop()
        total += current["size"]
        stack.extend(current["children"])
    return total


def shortest_path(graph: dict[str, list[str]], start: str, goal: str) -> list[str] | None:
    came_from: dict[str, str | None] = {start: None}  # also records what we've seen
    waiting = deque([start])
    while waiting:
        place = waiting.popleft()
        if place == goal:
            path = []
            while place is not None:
                path.append(place)
                place = came_from[place]
            return path[::-1]
        for neighbour in graph[place]:
            if neighbour not in came_from:
                came_from[neighbour] = place
                waiting.append(neighbour)
    return None


# ---------------------------------------------------------------------------
# Exercise 3: ring buffer
# ---------------------------------------------------------------------------
class BufferFull(Exception):
    pass


class RingBuffer:
    def __init__(self, capacity: int, when_full: str = "refuse") -> None:
        if capacity < 1:
            raise ValueError("capacity must be at least 1")
        if when_full not in ("refuse", "overwrite"):
            raise ValueError(f"unknown policy {when_full!r}")
        self._slots: list[object] = [None] * capacity
        self._start = 0
        self._size = 0
        self._when_full = when_full

    def push(self, item: object) -> None:
        if self._size == len(self._slots):
            if self._when_full == "refuse":
                raise BufferFull(f"{self._size} items already")
            self.pop()
        self._slots[(self._start + self._size) % len(self._slots)] = item
        self._size += 1

    def pop(self) -> object:
        if self._size == 0:
            raise IndexError("the buffer is empty")
        item = self._slots[self._start]
        self._slots[self._start] = None  # don't keep the item alive
        self._start = (self._start + 1) % len(self._slots)
        self._size -= 1
        return item

    def __len__(self) -> int:
        return self._size

    def __iter__(self) -> Iterator[object]:
        for offset in range(self._size):
            yield self._slots[(self._start + offset) % len(self._slots)]


def main() -> None:
    print("Exercise 1: call centre")
    centre = CallCentre(limit=3)
    assert [centre.call(name) for name in ("asha", "ravi", "ravi", "mira")] == [True, True, True, False]
    centre.hang_up("ravi")
    assert centre.answer() == "asha" and centre.call("dev") and centre.position("dev") == 1
    print("  oldest first, never more than 3")

    print("\nExercise 2: deep folders and cyclic graphs")
    folder: dict = {"name": "last", "size": 1, "children": []}
    for i in range(50_000):
        folder = {"name": str(i), "size": 1, "children": [folder]}
    print(f"  total size {folder_sizes(folder)}")
    graph = {"A": ["B", "C"], "B": ["A", "D"], "C": ["D"], "D": ["A"], "E": []}
    assert shortest_path(graph, "A", "D") == ["A", "B", "D"]
    assert shortest_path(graph, "A", "E") is None and shortest_path(graph, "A", "A") == ["A"]
    print(f"  {shortest_path(graph, 'A', 'D')}")

    print("\nExercise 3: ring buffer")
    ring = RingBuffer(3, when_full="overwrite")
    for number in range(5):
        ring.push(number)
    assert list(ring) == [2, 3, 4] and ring.pop() == 2 and len(ring) == 2
    print(f"  {list(ring)}")
    strict = RingBuffer(1)
    strict.push("a")
    try:
        strict.push("b")
    except BufferFull as error:
        print(f"  refused: {error}")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. Two uses each?
   Stack: undo and redo, and matching brackets in a parser. Queue: requests
   waiting for a printer or a worker, and messages in a broker.

2. Why deque for a queue?
   Removing from the front of a list shifts every other item, which is O(n).
   A deque removes from either end in O(1).

3. What does queue.Queue add?
   It's made for threads: get() waits until there's an item, put() waits when
   the queue is full, and task_done() with join() tells you when all work is
   finished. A deque has no waiting.

4. The producer is faster?
   Limit the queue and make the producer wait, refuse new work with an error,
   drop the oldest or newest items if losing them is acceptable, or add
   consumers. An unlimited queue only delays the problem.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

import heapq
import itertools
from collections.abc import Iterable, Iterator


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. It's a min-heap, but higher numbers should print first. Negate them.
#   2. next() calls list.pop(), which takes the last element, not the top.
#   3. Equal priorities compare Job objects and crash. Add a counter, which
#      also gives arrival order.
#   4. raise_priority() writes into the middle of the heap, which breaks its
#      order. Heapify afterwards, or use lazy deletion as in Exercise 3.
# ---------------------------------------------------------------------------
class Job:
    def __init__(self, name: str) -> None:
        self.name = name


class PrintQueue:
    def __init__(self) -> None:
        self._heap: list[tuple[int, int, Job]] = []
        self._counter = itertools.count()

    def add(self, job: Job, priority: int) -> None:
        heapq.heappush(self._heap, (-priority, next(self._counter), job))

    def next(self) -> Job:
        return heapq.heappop(self._heap)[-1]

    def raise_priority(self, job: Job, priority: int) -> None:
        for index, (_, order, existing) in enumerate(self._heap):
            if existing is job:
                self._heap[index] = (-priority, order, job)
                heapq.heapify(self._heap)  # O(n), fine for a short queue
                return
        raise ValueError(f"{job.name} is not in the queue")


# ---------------------------------------------------------------------------
# Exercise 2: leaderboard and merge
# ---------------------------------------------------------------------------
class Leaderboard:
    def __init__(self, k: int) -> None:
        self._k = k
        # The negated counter makes later entries smaller, so among equal
        # scores the newest is dropped first.
        self._heap: list[tuple[int, int, str]] = []
        self._counter = itertools.count()

    def add(self, name: str, score: int) -> None:
        heapq.heappush(self._heap, (score, -next(self._counter), name))
        if len(self._heap) > self._k:
            heapq.heappop(self._heap)

    def top(self) -> list[tuple[int, str]]:
        return [(score, name) for score, _, name in sorted(self._heap, reverse=True)]


def merge_logs(logs: list[Iterable[str]]) -> Iterator[str]:
    heap: list[tuple[str, int, Iterator[str]]] = []
    for index, log in enumerate(logs):
        lines = iter(log)
        first = next(lines, None)
        if first is not None:
            heap.append((first, index, lines))
    heapq.heapify(heap)
    while heap:
        line, index, lines = heap[0]
        yield line
        following = next(lines, None)
        if following is None:
            heapq.heappop(heap)
        else:
            heapq.heapreplace(heap, (following, index, lines))


# ---------------------------------------------------------------------------
# Exercise 3: lazy deletion. The dict knows each task's valid entry. Anything
# else in the heap is out of date and is skipped.
# ---------------------------------------------------------------------------
class TaskQueue:
    def __init__(self) -> None:
        self._heap: list[tuple[int, int, str]] = []
        self._live: dict[str, tuple[int, int, str]] = {}
        self._counter = itertools.count()

    def add(self, task: str, priority: int) -> None:
        entry = (priority, next(self._counter), task)
        self._live[task] = entry
        heapq.heappush(self._heap, entry)

    def cancel(self, task: str) -> None:
        del self._live[task]

    def pop(self) -> str:
        while self._heap:
            entry = heapq.heappop(self._heap)
            task = entry[-1]
            if self._live.get(task) is entry:
                del self._live[task]
                return task
        raise IndexError("the queue is empty")

    def __len__(self) -> int:
        return len(self._live)


def main() -> None:
    print("Exercise 1: print queue")
    queue = PrintQueue()
    jobs = {name: Job(name) for name in ("low", "high", "mid", "mid2")}
    for name, priority in (("low", 1), ("high", 5), ("mid", 3), ("mid2", 3)):
        queue.add(jobs[name], priority)
    queue.raise_priority(jobs["low"], 4)
    order = [queue.next().name for _ in range(4)]
    assert order == ["high", "low", "mid", "mid2"]
    print(f"  {order}")

    print("\nExercise 2: leaderboard and merge")
    board = Leaderboard(k=2)
    for name, score in (("asha", 50), ("ravi", 70), ("mira", 50), ("dev", 10)):
        board.add(name, score)
    assert board.top() == [(70, "ravi"), (50, "asha")]
    merged = list(merge_logs([["01 a", "04 d"], [], ["02 b", "03 c"]]))
    assert merged == ["01 a", "02 b", "03 c", "04 d"]
    print(f"  {board.top()} {merged}")

    print("\nExercise 3: cancellable tasks")
    tasks = TaskQueue()
    for task, priority in (("a", 2), ("b", 1), ("c", 2), ("d", 3)):
        tasks.add(task, priority)
    tasks.cancel("b")
    tasks.add("d", 1)
    assert len(tasks) == 3
    order = [tasks.pop() for _ in range(3)]
    assert order == ["d", "a", "c"] and len(tasks) == 0
    print(f"  {order}")
    try:
        tasks.cancel("b")
    except KeyError as error:
        print(f"  cancel twice: KeyError {error}")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. What does a heap guarantee?
   The smallest item is at the top, and adding or removing it is O(log n). It
   doesn't guarantee that the rest is sorted, and finding any other item is
   O(n).

2. How do you get a max-heap?
   Push negated priorities, so the largest becomes the smallest, and negate
   again when reading. For objects, negate the priority field in the tuple.

3. Why a counter?
   When priorities are equal, tuples compare the next element. A unique
   counter means the item itself is never compared, which would crash for
   ordinary objects, and it keeps arrival order for ties.

4. The 100 largest in a huge file?
   Read it line by line with a min-heap of 100 numbers. If a number is larger
   than the top, replace the top. That's O(n log 100) time and memory for only
   100 numbers.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

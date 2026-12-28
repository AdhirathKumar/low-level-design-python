"""Priority Queue / Heap in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

import heapq
import itertools


# Steps 2 and 3: priority first, then arrival order, then the item.
class PriorityQueue:
    def __init__(self) -> None:
        self._heap: list[tuple[int, int, object]] = []
        self._counter = itertools.count()

    def push(self, item: object, priority: int) -> None:
        heapq.heappush(self._heap, (priority, next(self._counter), item))

    def pop(self) -> object:
        if not self._heap:
            raise IndexError("the queue is empty")
        return heapq.heappop(self._heap)[-1]

    def __len__(self) -> int:
        return len(self._heap)


class Patient:
    def __init__(self, name: str) -> None:
        self.name = name


# Going deeper: the K largest items, holding only K of them.
def top_k(numbers: list[int], k: int) -> list[int]:
    heap: list[int] = []
    for number in numbers:
        heapq.heappush(heap, number)
        if len(heap) > k:
            heapq.heappop(heap)  # drop the smallest of the best
    return sorted(heap, reverse=True)


def main() -> None:
    print("Demo 1: heapq keeps only the top in place")
    heap: list[int] = []
    for number in (5, 9, 1, 7, 3):
        heapq.heappush(heap, number)
    print(f"  the list {heap} isn't sorted, but popping is: {[heapq.heappop(heap) for _ in range(5)]}")

    print("\nDemo 2: equal priorities without a counter")
    try:
        heapq.heappush(heap, (1, Patient("Asha")))
        heapq.heappush(heap, (1, Patient("Ravi")))
    except TypeError as error:
        print(f"  {error}")

    print("\nDemo 3: a queue that handles ties in arrival order")
    queue = PriorityQueue()
    for name, urgency in (("Asha", 3), ("Ravi", 1), ("Mira", 3), ("Dev", 1)):
        queue.push(Patient(name), urgency)
    print(f"  {[queue.pop().name for _ in range(len(queue))]}")

    print("\nDemo 4: top 3")
    print(f"  {top_k([4, 90, 12, 55, 7, 61], 3)}")


if __name__ == "__main__":
    main()

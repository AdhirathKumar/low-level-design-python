"""Stack & Queue in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

import queue
import threading
from collections import deque

PAIRS = {")": "(", "]": "[", "}": "{"}


# Demo 1 (Step 1): a stack remembers what was opened last.
def brackets_match(text: str) -> bool:
    stack: list[str] = []
    for char in text:
        if char in PAIRS.values():
            stack.append(char)
        elif char in PAIRS:
            if not stack or stack.pop() != PAIRS[char]:
                return False
    return not stack


# Demo 2 (Step 2): serve in arrival order.
class TicketCounter:
    def __init__(self) -> None:
        self._waiting: deque[str] = deque()

    def join(self, name: str) -> int:
        self._waiting.append(name)
        return len(self._waiting)

    def serve(self) -> str:
        if not self._waiting:
            raise IndexError("nobody is waiting")
        return self._waiting.popleft()


# Demo 3 (Going deeper): several workers sharing one queue.
def run_workers(numbers: list[int], workers: int) -> list[int]:
    jobs: queue.Queue[int | None] = queue.Queue()
    results: queue.Queue[int] = queue.Queue()

    def work() -> None:
        while (number := jobs.get()) is not None:
            results.put(number * number)

    threads = [threading.Thread(target=work) for _ in range(workers)]
    for thread in threads:
        thread.start()
    for number in numbers:
        jobs.put(number)
    for _ in threads:
        jobs.put(None)  # one stop signal per worker
    for thread in threads:
        thread.join()
    return sorted(results.get() for _ in numbers)


def main() -> None:
    print("Demo 1: matching brackets with a stack")
    for text in ("{[()]}", "([)]", "(("):
        print(f"  {text}: {brackets_match(text)}")

    print("\nDemo 2: first come, first served")
    counter = TicketCounter()
    for name in ("asha", "ravi", "mira"):
        counter.join(name)
    print(f"  {counter.serve()}, then {counter.serve()}")

    print("\nDemo 3: the last three items only")
    recent: deque[int] = deque(maxlen=3)
    recent.extend(range(10))
    print(f"  {list(recent)}")

    print("\nDemo 4: three workers, one thread-safe queue")
    print(f"  {run_workers([1, 2, 3, 4, 5], workers=3)}")


if __name__ == "__main__":
    main()

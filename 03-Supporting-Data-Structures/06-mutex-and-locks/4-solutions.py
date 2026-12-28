"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

import threading
import time
from collections import deque


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. lock is a class attribute, so every wallet in the system shares it.
#   2. withdraw() checks the balance before taking the lock. Two threads can
#      both pass the check and overdraw.
#   3. deposit() takes no lock, so simultaneous deposits are lost.
#   4. move_to() holds the lock and calls withdraw(), which takes it again: a
#      Lock can't be taken twice, so it freezes forever.
#   5. acquire()/release() without `with`: an error in between leaves the lock
#      taken for good.
# ---------------------------------------------------------------------------
class Wallet:
    _ids = iter(range(1, 1_000_000))

    def __init__(self, balance: int) -> None:
        self._id = next(self._ids)
        self._lock = threading.Lock()
        self._balance = balance
        self._history: list[int] = []

    @property
    def balance(self) -> int:
        with self._lock:
            return self._balance

    def _change(self, amount: int) -> None:
        """The caller must hold the lock."""
        if self._balance + amount < 0:
            raise ValueError("insufficient balance")
        self._balance += amount
        self._history.append(amount)

    def deposit(self, amount: int) -> None:
        with self._lock:
            self._change(amount)

    def withdraw(self, amount: int) -> bool:
        with self._lock:
            if self._balance < amount:
                return False
            self._change(-amount)
            return True

    def move_to(self, other: "Wallet", amount: int) -> bool:
        if other is self:
            return True
        first, second = sorted((self, other), key=lambda wallet: wallet._id)
        with first._lock, second._lock:
            if self._balance < amount:
                return False
            self._change(-amount)
            other._change(amount)
            return True


# ---------------------------------------------------------------------------
# Exercise 2: one lock per show
# ---------------------------------------------------------------------------
class Show:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._taken: set[str] = set()

    def reserve(self, seat: str) -> bool:
        with self._lock:
            if seat in self._taken:
                return False
            self._taken.add(seat)
            return True


class Cinema:
    def __init__(self, shows: list[str]) -> None:
        self._shows = {name: Show() for name in shows}  # never changes afterwards
        self.emails: list[str] = []

    def book(self, show: str, seat: str, user: str) -> bool:
        if not self._shows[show].reserve(seat):
            return False
        self._send_email(user)
        return True

    def _send_email(self, user: str) -> None:
        time.sleep(0.01)
        self.emails.append(user)


# ---------------------------------------------------------------------------
# Exercise 3: blocking queue. Both conditions share one lock.
# ---------------------------------------------------------------------------
class QueueClosed(Exception):
    pass


class BlockingQueue:
    def __init__(self, capacity: int) -> None:
        self._items: deque[object] = deque()
        self._capacity = capacity
        self._closed = False
        lock = threading.Lock()
        self._not_empty = threading.Condition(lock)
        self._not_full = threading.Condition(lock)

    def put(self, item: object) -> None:
        with self._not_full:
            self._not_full.wait_for(lambda: self._closed or len(self._items) < self._capacity)
            if self._closed:
                raise QueueClosed
            self._items.append(item)
            self._not_empty.notify()

    def get(self, timeout: float | None = None) -> object:
        with self._not_empty:
            if not self._not_empty.wait_for(lambda: self._closed or self._items, timeout):
                raise TimeoutError("nothing arrived in time")
            if not self._items:
                raise QueueClosed
            item = self._items.popleft()
            self._not_full.notify()
            return item

    def close(self) -> None:
        with self._not_empty:
            self._closed = True
            self._not_empty.notify_all()
            self._not_full.notify_all()


def run_all(actions: list) -> None:
    threads = [threading.Thread(target=action) for action in actions]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()


def main() -> None:
    print("Exercise 1: no money lost or created")
    a, b = Wallet(100), Wallet(100)
    results: list[bool] = []
    run_all([lambda: results.append(a.withdraw(100))] * 5)
    assert results.count(True) == 1 and a.balance == 0
    run_all([lambda: b.deposit(10)] * 20 + [lambda: b.move_to(a, 5), lambda: a.move_to(b, 5)] * 20)
    assert a.balance + b.balance == 300
    print(f"  total {a.balance + b.balance}")

    print("\nExercise 2: one booking per seat")
    cinema = Cinema(["7pm", "9pm"])
    booked: list[bool] = []
    run_all([lambda: booked.append(cinema.book("7pm", "A1", "user"))] * 20)
    assert booked.count(True) == 1 and cinema.book("9pm", "A1", "user")
    print(f"  {booked.count(True)} of {len(booked)} got the seat")

    print("\nExercise 3: blocking queue")
    channel, received = BlockingQueue(capacity=2), []

    def produce(start: int) -> None:
        for number in range(start, start + 50):
            channel.put(number)

    def consume() -> None:
        while True:
            try:
                received.append(channel.get())
            except QueueClosed:
                return

    consumers = [threading.Thread(target=consume) for _ in range(3)]
    for consumer in consumers:
        consumer.start()
    run_all([lambda start=start: produce(start) for start in (0, 50, 100)])
    channel.close()
    for consumer in consumers:
        consumer.join()
    assert sorted(received) == list(range(150))
    try:
        BlockingQueue(1).get(timeout=0.05)
    except TimeoutError as error:
        print(f"  {len(received)} items, each exactly once; empty queue: {error}")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. What is a race condition?
   The result depends on which thread runs first. Two users request the last
   seat, both threads see it as free, and both book it. The check and the
   booking must happen as one step, under a lock.

2. Doesn't the GIL help?
   It protects the interpreter, not my logic. Threads can switch between any
   two bytecode steps, so "check, then change" can be interrupted. I still
   need locks for steps that belong together.

3. What is a deadlock?
   Two threads each hold a lock the other needs, so both wait forever. I
   always take locks in the same global order, for example by id, hold them
   briefly, and avoid calling unknown code while holding one.

4. Three servers?
   A lock in memory only covers one process, so the shared database must
   decide: a unique constraint on show and seat, a conditional update, or a
   row lock in a transaction. Whoever succeeds gets the seat.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

"""Mutex / Locks in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

import threading
import time


# Demo 1 (Step 1): check, then act, with a gap in between.
class UnsafeShow:
    def __init__(self, seats: int) -> None:
        self.seats = seats

    def book(self) -> bool:
        if self.seats == 0:
            return False
        time.sleep(0.001)  # pretend: some work, during which others get in
        self.seats -= 1
        return True


# Demo 2 (Step 2): the check and the change are one step.
class SafeShow:
    def __init__(self, seats: int) -> None:
        self.seats = seats
        self._lock = threading.Lock()

    def book(self) -> bool:
        with self._lock:
            if self.seats == 0:
                return False
            time.sleep(0.001)
            self.seats -= 1
            return True


# Demo 3 (Going deeper): always lock in the same order.
class Account:
    def __init__(self, account_id: int, balance: int) -> None:
        self.id = account_id
        self.balance = balance
        self.lock = threading.Lock()


def transfer(source: Account, target: Account, amount: int) -> bool:
    if source is target:
        return True
    first, second = sorted((source, target), key=lambda account: account.id)
    with first.lock, second.lock:
        if source.balance < amount:
            return False
        source.balance -= amount
        target.balance += amount
        return True


def run_together(count: int, action) -> None:
    threads = [threading.Thread(target=action) for _ in range(count)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()


def main() -> None:
    for name, show in (("Demo 1: no lock", UnsafeShow(5)), ("Demo 2: with a lock", SafeShow(5))):
        sold: list[bool] = []
        run_together(20, lambda: sold.append(show.book()))
        print(f"{name}: 20 people, 5 seats, {sum(sold)} tickets sold, {show.seats} seats left")

    print("\nDemo 3: transfers in both directions, no deadlock")
    a, b = Account(1, 1000), Account(2, 1000)

    def back_and_forth() -> None:
        for _ in range(200):
            transfer(a, b, 5)
            transfer(b, a, 5)

    run_together(8, back_and_forth)
    print(f"  total money: {a.balance + b.balance}")


if __name__ == "__main__":
    main()

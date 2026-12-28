# Mutex / Locks — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Mutex / Locks in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a wallet

*Tests: locking too little, too much, or in the wrong place.*

Money must never be lost, created or overdrawn. Find **at least 4** problems.

```python
import threading
import time

class Wallet:
    lock = threading.Lock()

    def __init__(self, balance):
        self.balance = balance
        self.history = []

    def deposit(self, amount):
        balance = self.balance
        time.sleep(0.001)                 # pretend: some work
        self.balance = balance + amount

    def withdraw(self, amount):
        if self.balance >= amount:
            self.lock.acquire()
            time.sleep(0.001)
            self.balance -= amount
            self.history.append(-amount)
            self.lock.release()
            return True
        return False

    def move_to(self, other, amount):
        with self.lock:
            if self.withdraw(amount):
                other.deposit(amount)
```

> Hint: withdraw 100 twice at the same time from a balance of 100. Follow `move_to` line by line: which lock does each step need? What if an error happens between `acquire` and `release`?

---

## Exercise 2 — Refactor one big lock

*Tests: reducing waiting without losing safety.*

```python
import threading
import time

class Cinema:
    def __init__(self, shows):
        self.lock = threading.Lock()
        self.seats = {name: set() for name in shows}
        self.emails = []

    def book(self, show, seat, user):
        with self.lock:
            if seat in self.seats[show]:
                return False
            self.seats[show].add(seat)
            time.sleep(0.01)              # pretend: sending an email
            self.emails.append(user)
            return True
```

Refactor so that:
1. Bookings for different shows don't wait for each other.
2. The email is sent outside the lock.
3. Two users can never get the same seat.
4. Prove it: 20 threads that want the same seat give exactly one booking.

---

## Exercise 3 — Build a bounded blocking queue

*Tests: waiting with a `Condition`.*

1. `BlockingQueue(capacity)` with `put(item)` and `get()`.
2. `put` waits while the queue is full, and `get` waits while it's empty. No busy loops.
3. `get(timeout=0.05)` raises `TimeoutError` if nothing arrives in time.
4. `close()` wakes everyone up. After that, `put` raises an error, and `get` returns the remaining items, then raises.
5. Test it with 3 producers and 3 consumers: every item arrives exactly once.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. What is a race condition? Give an example from a booking system.
2. Doesn't the GIL make Python code thread-safe?
3. What is a deadlock, and how do you prevent it?
4. Your API runs on three servers. How do you stop double booking?

# Mutex / Locks

**Phase 3 · Week 5 — Data Structures for LLD** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

**A lock (or mutex) lets only one thread at a time run a piece of code.** You need one whenever several threads read *and then* change the same data.

This is the most common follow-up in LLD rounds: "what if two people book the last seat at the same time?"

## Start from what you know: your endpoints already run in threads

FastAPI runs plain `def` endpoints in a thread pool, so two requests can run this at the same moment:

```python
seats_left = 1

@app.post("/book")
def book():
    global seats_left
    if seats_left > 0:           # both requests see 1
        charge_card()            # both charge
        seats_left -= 1          # now -1
```

## Step 1 — Name the problem

This is a **race condition**: the result depends on timing. The pattern to look for is **check, then act**. Between the check and the action, another thread can change the answer.

## Step 2 — Put a lock around the whole decision

```python
import threading

class Show:
    def __init__(self, seats: int):
        self._seats = seats
        self._lock = threading.Lock()

    def book(self) -> bool:
        with self._lock:                 # others wait here
            if self._seats == 0:
                return False
            self._seats -= 1
            return True
```

`with` releases the lock even if an error is raised. The check **and** the change must be inside; locking only one of them doesn't help.

## Step 3 — Keep it short

```python
def book(self) -> bool:
    with self._lock:
        if self._seats == 0:
            return False
        self._seats -= 1
    send_email()                         # slow work goes outside
    return True
```

While you hold the lock, everyone else waits.

## "But Python has the GIL"

The GIL protects Python's own internals, not your logic. A thread can be paused between any two steps, and `x += 1` is several steps: read, add, write. Check-then-act is always unsafe without a lock.

## Which tool when

| You need… | Use |
|---|---|
| One thread at a time | `threading.Lock` |
| A method that calls another method with the same lock | `threading.RLock` |
| At most N at a time | `threading.Semaphore(N)` |
| Wait until something becomes true | `threading.Condition` or `Event` |
| Hand work to other threads | `queue.Queue`: often no lock needed |
| `async def` code | `asyncio.Lock`, if there's an `await` in the critical part |

**Check the core:** close this file and write a thread-safe `BankAccount.withdraw`.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### Deadlock

Thread 1 holds lock A and waits for B. Thread 2 holds B and waits for A. Both wait forever. The standard fix is to **always take locks in the same order**, for example by account id:

```python
first, second = sorted((source, target), key=lambda account: account.id)
with first.lock, second.lock:
    ...
```

### `Lock` vs `RLock`

A `Lock` can't be taken twice, not even by the thread that holds it: calling a locked method from another locked method freezes. An `RLock` allows it. Often a cleaner fix is a private helper that assumes the lock is already held.

### One big lock or many small ones?

One lock per show, not one for the whole cinema: bookings for different films shouldn't wait for each other. Start simple, and split when waiting becomes a problem.

### Several processes or servers

A `threading.Lock` works inside one process only. Across workers, let the database decide: `UPDATE ... SET seats = seats - 1 WHERE id = ? AND seats > 0`, a unique constraint, or `SELECT ... FOR UPDATE`.

### Common mistakes

- Reading shared data without the lock while others write it.
- Holding a lock during network calls.
- Returning a reference to the protected list, so callers change it without the lock.
- A blocking `threading.Lock` in `async def`: it can stop the whole event loop.

### In interviews

- Name the critical section: "check and assign must be one step".
- Then say how it would work with several servers.

### FastAPI connection

`def` endpoints run in threads: use `threading.Lock`. `async def` endpoints share one thread and switch only at `await`, so code between two `await`s can't be interrupted.

## Self-check

- [ ] Can I spot check-then-act in a method?
- [ ] Can I explain deadlock and how to prevent it?
- [ ] Can I explain why the GIL isn't enough?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a wallet
2. Refactor one big lock
3. Build a bounded blocking queue
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

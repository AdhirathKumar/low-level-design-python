# Observer — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Observer in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in an auction

*Tests: the classic notification mistakes.*

Every observer should hear about every accepted bid, and see the new highest bid. Find **at least 3** problems.

```python
class Auction:
    observers = []

    def __init__(self):
        self.highest = 0

    def subscribe(self, observer):
        self.observers.append(observer)

    def unsubscribe(self, observer):
        self.observers.remove(observer)

    def bid(self, amount):
        if amount <= self.highest:
            return
        for observer in self.observers:
            observer.update(self)
        self.highest = amount

class OneTimeWatcher:
    def __init__(self):
        self.seen = []

    def update(self, auction):
        self.seen.append(auction.highest)
        auction.unsubscribe(self)
```

> Hint: subscribe two one-time watchers and bid once. Look at what each one saw. Then create a second auction.

---

## Exercise 2 — Refactor hard-wired reactions

*Tests: removing knowledge from the subject.*

```python
class SignupService:
    def __init__(self):
        self.users, self.emails, self.stats = [], [], {"signups": 0}

    def signup(self, name, referred_by=None):
        self.users.append(name)
        self.emails.append(f"welcome {name}")
        self.stats["signups"] += 1
        if referred_by:
            self.emails.append(f"thanks {referred_by}")
```

Refactor so that:
1. `SignupService` stores the user and announces an immutable `UserSignedUp` event.
2. Welcome emails, statistics and referral thanks are separate observers.
3. If one observer fails, the signup still succeeds and the others still run. Failures are collected so you can inspect them.

---

## Exercise 3 — Build an event bus

*Tests: from Observer to pub/sub.*

1. `EventBus.subscribe(event_type, handler)` returns a function that unsubscribes. Calling it twice does no harm.
2. `publish(event)` calls the handlers registered for that event's type, in the order they subscribed.
3. A handler subscribed to a parent class also receives child events.
4. A handler may subscribe or unsubscribe during `publish` without breaking the current delivery.
5. `publish` returns how many handlers ran.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. What does the subject know about its observers?
2. What's the difference between Observer and pub/sub?
3. What should happen when one observer raises an exception?
4. How can Observer cause a memory leak?

# Event Sourcing Model — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Event Sourcing Model in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in an event-sourced account

*Tests: the rules that make event sourcing work.*

Find **at least 4** problems.

```python
class Account:
    def __init__(self, events, mailer):
        self.balance = 0
        self.events = events
        self.mailer = mailer
        for e in events:
            self.apply(e)

    def apply(self, event):
        if event["type"] == "deposited":
            self.balance += event["amount"]
        elif event["type"] == "withdrawn":
            if self.balance < event["amount"]:
                raise ValueError("insufficient")
            self.balance -= event["amount"]
            self.mailer.append(f"you withdrew {event['amount']}")

    def deposit(self, amount):
        event = {"type": "deposited", "amount": amount}
        self.apply(event)
        self.events.append(event)

    def withdraw(self, amount):
        event = {"type": "withdrawn", "amount": amount}
        self.apply(event)
        self.events.append(event)

    def fix_last(self, amount):
        self.events[-1]["amount"] = amount
```

> Hint: load an account twice and count the emails. Load two copies with the same list, and use both. Call `fix_last` and compare the balance. What happens to an event type nobody knows?

---

## Exercise 2 — Refactor old event versions

*Tests: events live longer than code.*

```python
def total(events):
    result = 0
    for e in events:
        if e["type"] == "sale":
            if "v" not in e:
                result += int(float(e["price"]) * 100)          # v1: "12.50" in rupees
            elif e["v"] == 2:
                result += e["price_paise"]                      # v2: paise
            elif e["v"] == 3:
                result += e["price_paise"] * e["quantity"]      # v3: with quantity
        elif e["type"] == "refund":
            result -= e["amount"] if e.get("v", 1) >= 2 else e["amount"] * 100
    return result
```

Refactor so that:
1. Old events are converted step by step: v1 → v2 → v3. Each step is one small function.
2. The business code sees only the newest version, as dataclasses.
3. Stored events are never changed.
4. An unknown type or a version from the future gives a clear error.
5. Careful: is `int(float("19.99") * 100)` right?

---

## Exercise 3 — Build a shopping cart with events

*Tests: deciding, applying, projections and undo.*

1. Events: `ItemAdded`, `ItemRemoved`, `CheckedOut`. After checking out, nothing can change.
2. `CartService.handle(cart_id, command)` loads, decides, saves, and tries again up to 3 times after a version conflict.
3. `undo(cart_id)` doesn't delete anything: it adds an event that reverses the last one. Checking out can't be undone.
4. A projection counts how often each product was removed *without being bought in the same cart*.
5. The projection can be built later from all events, and gives the same result as one that was there from the start.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. What is event sourcing? When would you *not* use it?
2. Why does applying an event never fail?
3. How do you handle two changes at once?
4. How do you keep loading fast after years?

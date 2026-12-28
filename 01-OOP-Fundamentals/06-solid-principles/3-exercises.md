# SOLID Principles — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick SOLID Principles in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the broken principles

*Tests: naming violations, as you would in a design review.*

This code breaks **all five** principles. Find one place for each letter and say how you'd fix it.

```python
class Worker:
    def work(self):
        return "working"

    def eat(self):
        return "eating"

class Robot(Worker):
    def eat(self):
        raise NotImplementedError("robots don't eat")

class MySQL:
    def __init__(self):
        self.rows = []

    def insert(self, row):
        self.rows.append(row)

class WorkerManager:
    def __init__(self):
        self.db = MySQL()

    def run_day(self, workers):
        for w in workers:
            w.work()
            w.eat()

    def pay(self, worker, kind):
        if kind == "hourly":
            amount = 8 * 100
        elif kind == "salaried":
            amount = 1000
        self.db.insert(amount)
        return amount

    def report_html(self):
        return "<br>".join(str(r) for r in self.db.rows)
```

> Hint: what happens to `run_day` with a `Robot`? What happens to `pay` with a kind nobody thought of?

---

## Exercise 2 — Refactor a function that does everything

*Tests: applying S, O and D to existing code.*

```python
import json

def export_users(users, fmt, path):
    active = [u for u in users if u["active"]]
    if fmt == "json":
        text = json.dumps(active)
    elif fmt == "csv":
        text = "\n".join(f"{u['name']},{u['email']}" for u in active)
    else:
        raise ValueError(fmt)
    with open(path, "w") as f:
        f.write(text)
```

Refactor so that:
1. Filtering, formatting and writing are separate.
2. A new format needs no edits to existing classes.
3. You can test the whole flow without touching the disk.

---

## Exercise 3 — Build a notification rule engine

*Tests: designing with all five in mind.*

1. An `Alert` has a `level` (1 to 5) and a `message`.
2. A **rule** decides whether an alert should be sent. Write `MinLevel(level)` and `Contains(text)`.
3. A **channel** sends a message. Write one that stores messages in a list.
4. `AlertRouter` takes a list of `(rule, channel)` pairs. For each alert, it sends to every channel whose rule matches, and returns how many matched.
5. Add `AllOf(rules)`, which matches when every inner rule does, **without editing any class you've already written**.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. What does "single responsibility" really mean? Is it "one method per class"?
2. Explain Liskov substitution with an example that isn't about birds or squares.
3. What's the difference between dependency injection and dependency inversion?
4. When can following SOLID make code worse?

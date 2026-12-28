# Chain of Responsibility — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Chain of Responsibility in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a support desk

*Tests: broken links in a chain.*

Every ticket must be solved by the first level that can, or rejected clearly. Find **at least 3** problems.

```python
class Level:
    def __init__(self, name, max_severity):
        self.name = name
        self.max_severity = max_severity
        self.next = None

    def then(self, level):
        self.next = level
        return self

    def handle(self, severity):
        if severity <= self.max_severity:
            print(f"{self.name} solved it")
        if self.next:
            self.next.handle(severity)

def build():
    return Level("bot", 1).then(Level("agent", 3)).then(Level("engineer", 5))
```

> Hint: draw the chain that `build()` really creates. Send in severity 1, then severity 9.

---

## Exercise 2 — Refactor nested validation

*Tests: turning conditions into a chain.*

```python
def register(form, existing):
    if form.get("email") and "@" in form["email"]:
        if len(form.get("password", "")) >= 8:
            if form["email"] not in existing:
                existing.add(form["email"])
                return "ok"
            else:
                return "email taken"
        else:
            return "password too short"
    else:
        return "invalid email"
```

Refactor so that:
1. Each check is separate and returns an error message or `None`.
2. The checks run in order and stop at the first error.
3. The order is visible in one place.
4. A second mode, `all_errors`, runs every check and returns all the messages.

---

## Exercise 3 — Build an ATM cash dispenser

*Tests: a chain where every handler does part of the work.*

1. A `NoteDispenser(value, count)` gives out as many of its notes as it can, then passes the rest on.
2. `ATM({2000: 2, 500: 10, 100: 5})` builds the chain from the largest note down.
3. `withdraw(4600)` returns `{2000: 2, 500: 1, 100: 1}`.
4. If the exact amount can't be made, raise an error and **don't** reduce any note count.
5. Notes must run out correctly over several withdrawals.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. What is Chain of Responsibility? Where do you use it already?
2. What should happen when no handler accepts a request?
3. How does it differ from Decorator?
4. Why might a list be better than linked handlers?

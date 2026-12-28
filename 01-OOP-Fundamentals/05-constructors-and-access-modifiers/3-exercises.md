# Constructors & Access Modifiers — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Constructors & Access Modifiers in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a session class

*Tests: constructors that produce broken objects.*

Every session should have its own creation time and roles, and be usable straight away. Find **at least 4** problems.

```python
import time

class Session:
    def __init__(self, user, created=time.time(), roles=[]):
        self.user = user
        self.created = created
        self.roles = roles
        self.setup()

    def setup(self):
        pass

    @classmethod
    def guest(cls):
        return Session("guest")

class AdminSession(Session):
    def __init__(self, user):
        super().__init__(user)
        self.level = 10

    def setup(self):
        self.roles.append(f"admin-{self.level}")
```

> Hint: create two sessions a moment apart. Then try `AdminSession("asha")`, and check the type a subclass gets from `guest()`.

---

## Exercise 2 — Refactor a constructor full of flags

*Tests: replacing flags with named constructors.*

```python
class Report:
    def __init__(self, title, is_pdf, is_csv, landscape, delimiter):
        self.title = title
        self.is_pdf = is_pdf
        self.is_csv = is_csv
        self.landscape = landscape
        self.delimiter = delimiter

Report("Sales", True, False, True, None)
Report("Sales", False, True, False, ",")
```

Refactor so that:
1. Calls read clearly, e.g. `Report.pdf("Sales", landscape=True)` and `Report.csv("Sales")`.
2. A report that is both PDF and CSV, or neither, can't be created.
3. A CSV report has no `landscape`, and a PDF report has no `delimiter`.

---

## Exercise 3 — Build an IP address class

*Tests: valid objects, alternative constructors and read-only state.*

1. `IPv4(a, b, c, d)` accepts four integers from 0 to 255. Anything else raises `ValueError`.
2. `IPv4.parse("192.168.1.10")` and `IPv4.from_int(3232235786)` build the same address.
3. `str(ip)` and `int(ip)` convert back.
4. The address can't be changed, and equal addresses are equal and hashable.
5. `is_private` is a read-only property: true for `10.x.x.x`, `172.16.x.x` to `172.31.x.x`, and `192.168.x.x`.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. Python has no constructor overloading. What do you do instead?
2. How do `public`, `protected` and `private` map to Python?
3. What's the difference between `__new__` and `__init__`?
4. Why pass a database client into `__init__` instead of creating it there?

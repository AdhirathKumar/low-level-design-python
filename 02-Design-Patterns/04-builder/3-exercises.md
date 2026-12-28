# Builder — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Builder in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in an email builder

*Tests: the usual builder mistakes.*

An email needs a recipient, and a built email must never change. Find **at least 4** problems.

```python
class Email:
    def __init__(self, to, subject, attachments):
        self.to = to
        self.subject = subject
        self.attachments = attachments

class EmailBuilder:
    _attachments = []

    def __init__(self):
        self._to = None
        self._subject = ""

    def to(self, address):
        self._to = address
        return self

    def subject(self, text):
        self._subject = text

    def attach(self, name):
        self._attachments.append(name)
        return self

    def build(self):
        return Email(self._to, self._subject, self._attachments)
```

> Hint: chain `.subject()` in the middle. Then build two emails with two different builders and compare their attachments.

---

## Exercise 2 — Refactor a function with too many arguments

*Tests: deciding whether a builder is the right answer.*

```python
def make_server(host, port, ssl, cert, workers, routes, debug):
    if ssl and not cert:
        raise ValueError("ssl needs a cert")
    if debug and workers > 1:
        raise ValueError("debug needs one worker")
    return {"host": host, "port": port, "ssl": ssl, "cert": cert,
            "workers": workers, "routes": routes, "debug": debug}

make_server("localhost", 8000, False, None, 1, ["/a", "/b"], True)
```

Refactor so that:
1. Calls read clearly, and `localhost`, `8000` and one worker are defaults.
2. Routes can be added one at a time from different modules.
3. `ssl` and `cert` can't get out of step.
4. The result is immutable, and both rules still hold.

---

## Exercise 3 — Build a workout plan builder

*Tests: writing a builder from requirements.*

1. `WorkoutBuilder(name)` with `warmup(minutes)`, `exercise(name, sets, reps)`, `rest(seconds)` and `build()`, all chainable except `build()`.
2. `rest()` applies to the exercise added just before it. Calling it first raises an error.
3. `build()` returns a frozen `Workout`. It needs at least one exercise.
4. `workout.total_sets` is a read-only property.
5. The same builder can be used to build a second, longer workout without changing the first.
6. Write a `beginner_plan()` recipe function.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. What problem does Builder solve that keyword arguments don't?
2. Why should `build()` return an immutable object?
3. What is a director?
4. How is Builder different from Factory?

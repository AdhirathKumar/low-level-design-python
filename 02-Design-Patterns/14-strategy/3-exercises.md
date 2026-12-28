# Strategy — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Strategy in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in delivery pricing

*Tests: strategies that aren't interchangeable.*

Any strategy should work for any order, and orders must not affect each other. Find **at least 3** problems.

```python
class FlatRate:
    def cost(self, weight):
        return 50

class ByWeight:
    def cost(self, weight, rate):
        return weight * rate

class FreeOverTotal:
    def __init__(self):
        self.total = 0

    def cost(self, weight, price=0):
        self.total += price
        return 0 if self.total > 1000 else 50

class Order:
    def __init__(self, weight, price, delivery):
        self.weight = weight
        self.price = price
        self.delivery = delivery

    def delivery_cost(self):
        if type(self.delivery) == ByWeight:
            return self.delivery.cost(self.weight, 10)
        if type(self.delivery) == FreeOverTotal:
            return self.delivery.cost(self.weight, self.price)
        return self.delivery.cost(self.weight)
```

> Hint: share one `FreeOverTotal` between two orders of 600. Then write a new strategy and see what else you must edit.

---

## Exercise 2 — Refactor a sorting and filtering function

*Tests: strategies as functions.*

```python
def top_movies(movies, mode, limit):
    if mode == "rating":
        movies = sorted(movies, key=lambda m: -m["rating"])
    elif mode == "newest":
        movies = sorted(movies, key=lambda m: -m["year"])
    elif mode == "hidden_gems":
        movies = [m for m in movies if m["votes"] < 1000]
        movies = sorted(movies, key=lambda m: -m["rating"])
    return movies[:limit]
```

Refactor so that:
1. Each mode is a function that takes and returns a list of movies.
2. `top_movies` has no `if` on the mode, and unknown modes raise a clear error.
3. Modes can be combined, e.g. "newest hidden gems", without writing a new sort.

---

## Exercise 3 — Build a password checker

*Tests: composing strategies.*

1. A rule has `check(password) -> str | None`: an error message, or `None` if it passes.
2. Rules: `MinLength(n)`, `HasDigit()` and `NotIn(words)`, which ignores case.
3. `PasswordPolicy(rules).errors(password)` returns every message, not only the first.
4. Build two policies, "basic" and "admin", in a registry.
5. Accept plain functions as rules too, without changing the rule classes.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. What problem does Strategy solve?
2. When is a function better than a strategy class?
3. How is Strategy different from State?
4. The `if/elif` has to go somewhere. Where, and why is that better?

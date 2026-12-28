# Template Method — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Template Method in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a report template

*Tests: templates that rely on good behaviour.*

Every report must open, write its body, and always close. Find **at least 3** problems.

```python
class Report:
    def __init__(self):
        self.log = []

    def generate(self):
        self.open()
        self.body()
        self.close()
        return self.log

    def open(self):
        self.log.append("open")

    def body(self):
        pass

    def close(self):
        self.log.append("close")

class SalesReport(Report):
    def open(self):
        self.log.append("header")

    def body(self):
        self.log.append(f"average {100 / 0}")

class StockReport(Report):
    def bdy(self):
        self.log.append("stock")
```

> Hint: generate a `StockReport`. Then generate a `SalesReport`, catch the error, and check whether it was closed.

---

## Exercise 2 — Refactor duplicated game loops

*Tests: extracting the fixed workflow.*

```python
def play_dice(rolls):
    log, scores, turn = [], [0, 0], 0
    while max(scores) < 10:
        scores[turn] += rolls.pop(0)
        log.append(f"p{turn + 1}={scores[turn]}")
        turn = 1 - turn
    log.append(f"p{scores.index(max(scores)) + 1} wins")
    return log

def play_takeaway(moves):
    log, left, turn = [], 7, 0
    while left > 0:
        left -= moves.pop(0)
        log.append(f"p{turn + 1} leaves {left}")
        turn = 1 - turn
    log.append(f"p{2 - turn} wins")
    return log
```

Refactor so that:
1. A `Game` parent owns the loop, the turn order and the winner line.
2. Each game says only how a move works, when it's over and who won.
3. Both games produce the same logs as before.

---

## Exercise 3 — Build a data pipeline

*Tests: the pattern from requirements.*

1. `Pipeline.run()` performs: connect, extract, transform, load, disconnect.
2. `extract()` and `load(rows)` are abstract. `transform(rows)` returns the rows unchanged by default.
3. `on_error(error)` is a hook. It's called when a step fails, and then the error continues.
4. `disconnect()` always runs once `connect()` has succeeded.
5. Write `UppercaseNames`, which transforms, and a pipeline whose `load` fails. Record the steps to prove the order.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. What stays fixed and what varies in Template Method?
2. What's a hook, and how is it different from an abstract step?
3. Template Method or Strategy: how do you choose?
4. Why is an empty hook better than asking subclasses to call `super()`?

# Interpreter — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Interpreter in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a filter language

*Tests: evaluating trees correctly.*

A filter should be reusable for many records and give the right answer for each. Find **at least 3** problems.

```python
class Equals:
    def __init__(self, record, field, value):
        self.actual = record.get(field)
        self.value = value

    def evaluate(self):
        return self.actual == self.value

class And:
    def __init__(self, *parts):
        self.parts = parts

    def evaluate(self):
        for part in self.parts:
            return part.evaluate()

class Not:
    def __init__(self, part):
        self.part = part

    def evaluate(self):
        return not self.part

def run_text(record, text):
    return eval(text, {}, record)
```

> Hint: use one filter on two records. Evaluate `And(true, false)`. Evaluate `Not(...)` of something false. What could a user type into `run_text`?

---

## Exercise 2 — Refactor hard-coded discount rules

*Tests: turning conditions into data.*

```python
def discount(order):
    if order["total"] >= 1000 and order["country"] == "IN":
        return 10
    if order["items"] >= 5 or order["first_order"]:
        return 5
    return 0
```

Refactor so that:
1. Conditions are expression objects that can be combined with `&`, `|` and `~`.
2. The rules are a list of `(condition, percent)` pairs, and the first match wins.
3. `str(condition)` gives readable text for a log.
4. The results are the same as before.

---

## Exercise 3 — Build a rule engine that reads JSON

*Tests: parsing a safe format into a tree.*

```python
rule = {"and": [
    {"field": "age", "op": ">=", "value": 18},
    {"not": {"field": "country", "op": "in", "value": ["XX", "YY"]}},
]}
```

1. `parse(rule)` builds an expression tree from nested dictionaries: `and`, `or`, `not`, and comparisons with `==`, `>=`, `<=` and `in`.
2. `evaluate(record)` returns `True` or `False`. A comparison with a missing field is `False`.
3. Unknown keys or operators raise `InvalidRule` with a helpful message, at parse time.
4. Rules nested deeper than 10 levels are refused.
5. No `eval()` anywhere.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. How does Interpreter relate to Composite?
2. What is the context, and why keep it out of the tree?
3. Why not just use `eval()`?
4. Users want to write their own discount rules. What would you build?

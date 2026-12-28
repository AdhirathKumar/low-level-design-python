# Vending Machine — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Vending Machine in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a vending machine

*Tests: order of checks and changes.*

Find **at least 4** problems.

```python
class Machine:
    def __init__(self, prices, stock):
        self.prices = prices
        self.stock = stock
        self.credit = 0
        self.cash = 0

    def insert(self, amount):
        self.credit += amount

    def select(self, code):
        self.stock[code] -= 1
        self.credit -= self.prices[code]
        if self.credit < 0:
            self.credit += self.prices[code]
            return None
        self.cash += self.prices[code]
        if self.stock[code] < 0:
            return None
        return code

    def cancel(self):
        return self.credit
```

> Hint: select with no money, twice, and look at the stock. Buy a sold-out item. Cancel twice.

---

## Exercise 2 — Refactor nested checks

*Tests: clear errors and one place for each rule.*

```python
def buy(machine, code, coins):
    if code in machine["slots"]:
        slot = machine["slots"][code]
        if slot["count"] > 0:
            total = sum(coins)
            if total >= slot["price"]:
                slot["count"] -= 1
                machine["cash"] += slot["price"]
                return slot["name"], total - slot["price"]
            else:
                return "NOT_ENOUGH", total
        else:
            return "SOLD_OUT", sum(coins)
    else:
        return "BAD_CODE", sum(coins)
```

Refactor so that:
1. Each problem is its own exception, with a common parent.
2. Product names and error codes can no longer be confused.
3. There's no nested `if`, and nothing changes when a check fails.
4. `Slot` protects its own count.

---

## Exercise 3 — Build a change calculator

*Tests: the hard part of the problem.*

1. `ChangeMaker(coins)` takes `{value: count}`.
2. `make(amount)` returns the **fewest coins** that add up to the amount, respecting the counts, and removes them.
3. If it's impossible, raise `NoExactChange` and change nothing.
4. `make(60)` with `{50: 1, 20: 3}` gives three 20s. `make(6)` with `{4: 1, 3: 2, 1: 2}` gives two 3s, not 4 + 1 + 1.
5. It stays fast for `make(990)` with 200 coins of each value.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. Draw the states and transitions from memory.
2. When would you use the State pattern here, and when not?
3. Why is "check first, then change" important in `select()`?
4. How would you add card payments?

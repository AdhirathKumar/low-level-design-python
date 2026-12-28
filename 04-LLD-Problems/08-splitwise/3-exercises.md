# Splitwise / Expense Sharing — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Splitwise / Expense Sharing in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in expense sharing

*Tests: money and balances.*

Find **at least 3** problems.

```python
class Splitwise:
    def __init__(self):
        self.owes = {}                      # {(debtor, creditor): amount}

    def add(self, payer, amount, people, kind="equal", values=None):
        if kind == "equal":
            share = round(amount / len(people), 2)
            for p in people:
                self.owes[(p, payer)] = share
        elif kind == "percent":
            for p, v in zip(people, values):
                self.owes[(p, payer)] = amount * v / 100

    def balance(self, person):
        return sum(v for (d, c), v in self.owes.items() if c == person) \
             - sum(v for (d, c), v in self.owes.items() if d == person)
```

> Hint: split 100 by 3 and add up the shares. Add two dinners with the same payer. Use percentages of 50 and 30.

---

## Exercise 2 — Refactor split types

*Tests: strategies with a shared rule.*

```python
def split(kind, total, people, values=None):
    if kind == "equal":
        return {p: total / len(people) for p in people}
    elif kind == "exact":
        return dict(zip(people, values))
    elif kind == "shares":                     # "I drank two, you drank one"
        return {p: total * v / sum(values) for p, v in zip(people, values)}
```

Refactor so that:
1. Each kind is a strategy that works with whole numbers.
2. Every result adds up to the total. That check exists once, and new strategies can't skip it.
3. Rounding differences are given out one unit at a time, to those who lost most.
4. Add "adjustment": equal, but some people pay a fixed amount extra.

---

## Exercise 3 — Build pairwise debts

*Tests: a different view of the same data.*

1. `Ledger.record(payer, shares)` stores who owes whom, **per pair**.
2. Debts between two people cancel out: if A owes B 50 and B owes A 20, then A owes B 30.
3. `settle(debtor, creditor, amount)` refuses to pay more than is owed.
4. `statement(person)` returns readable lines, such as `"owes ravi 30"` and `"is owed 20 by mira"`, sorted by name.
5. `cancel_cycles()` removes circular debts: A owes B 10, B owes C 10, C owes A 10 becomes nothing. Nobody's total balance may change.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. How do you store money, and why?
2. How do you split 100 between three people?
3. How does debt simplification work? Is it optimal?
4. An expense from last month was wrong. How do you correct it?

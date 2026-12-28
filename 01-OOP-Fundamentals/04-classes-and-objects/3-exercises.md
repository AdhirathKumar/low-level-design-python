# Classes & Objects — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Classes & Objects in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a product catalogue

*Tests: shared state, equality and hashing.*

Two products with the same `sku` should count as the same product. Find **at least 4** problems.

```python
class Product:
    count = 0
    reviews = []

    def __init__(self, sku, name, price):
        self.sku = sku
        self.name = name
        self.price = price
        self.count += 1

    def add_review(self, text):
        self.reviews.append(text)

    def __eq__(self, other):
        return self.sku == other.sku and self.price == other.price

    def __hash__(self):
        return hash((self.sku, self.price))
```

> Hint: check `Product.count` after creating three products. Then put one in a `set`, change its price, and look for it. Then compare a product with `None`.

---

## Exercise 2 — Refactor dictionaries into classes

*Tests: finding the classes hiding in procedural code.*

```python
def make_account(owner):
    return {"owner": owner, "entries": []}

def add_entry(account, amount, note):
    account["entries"].append({"amount": amount, "note": note})

def balance(account):
    return sum(e["amount"] for e in account["entries"])

def largest_expense(account):
    expenses = [e for e in account["entries"] if e["amount"] < 0]
    return min(expenses, key=lambda e: e["amount"]) if expenses else None
```

Refactor so that:
1. `Entry` is an immutable value object, and a zero amount is rejected.
2. `Account` owns its entries; callers can read them but not change them.
3. `balance` reads like an attribute.
4. `largest_expense()` returns an `Entry` or `None`.

---

## Exercise 3 — Build a deck of cards

*Tests: modelling entities, values and collections.*

1. `Card(rank, suit)` is a value object: equal by value, usable in a `set`. An invalid rank or suit raises `ValueError`. `str(card)` gives something like `"A of Spades"`.
2. `Deck.standard()` is a class method that builds the 52 cards.
3. `len(deck)` works, and you can loop over a deck.
4. `shuffle(rng)` takes a `random.Random`, so tests can use a fixed seed.
5. `deal(n)` removes and returns `n` cards. It raises an error, and removes nothing, if there aren't enough.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. What's the difference between a class attribute and an instance attribute?
2. Why must `__eq__` and `__hash__` agree?
3. When would you use a dataclass, a Pydantic model or a plain class?
4. What's the difference between an entity and a value object?

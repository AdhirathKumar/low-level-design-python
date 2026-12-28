# E-commerce Cart — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick E-commerce Cart in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a cart

*Tests: stored totals and discounts.*

Find **at least 4** problems.

```python
class Cart:
    def __init__(self, items={}):
        self.items = items                    # {name: [price, quantity]}
        self.total = 0.0

    def add(self, name, price, quantity):
        self.items[name] = [price, quantity]
        self.total += price * quantity

    def remove(self, name):
        del self.items[name]

    def set_quantity(self, name, quantity):
        self.items[name][1] = quantity

    def apply_coupon(self, percent):
        self.total = self.total * (100 - percent) / 100

    def checkout(self, stock):
        for name, (price, quantity) in self.items.items():
            stock[name] -= quantity
        return self.total
```

> Hint: add the same product twice. Remove it and look at the total. Apply a coupon twice. Check out more than is in stock.

---

## Exercise 2 — Refactor discount rules

*Tests: independent promotions with a clear order.*

```python
def final_price(items, coupon, first_order):
    total = sum(i["price"] * i["qty"] for i in items)
    for i in items:
        if i["category"] == "books" and i["qty"] >= 3:
            total -= i["price"] * i["qty"] * 20 // 100
    if first_order:
        total -= min(total * 10 // 100, 200)
    if coupon == "SAVE100" and total >= 500:
        total -= 100
    elif coupon == "FREESHIP":
        return total
    return total + (40 if total < 1000 else 0)
```

Refactor so that:
1. Each discount is its own object. Shipping is separate from discounts.
2. The order in which they apply is visible in one list, and results stay the same.
3. The result lists each step with its label and amount.
4. An unknown coupon is reported to the user instead of being ignored.

---

## Exercise 3 — Build cart merging

*Tests: rules for conflicts.*

A visitor fills a cart, then logs in, and already has a saved cart.

1. `CartItem(product_id, quantity, added_at)` is immutable.
2. `merge(guest, saved, strategy, limits)` returns a new cart and changes neither input.
3. Strategies for products in both: `add` quantities, keep the `larger`, or keep the `newer`.
4. Quantities above a per-product limit are reduced, and the result says which ones.
5. Merging the same guest cart twice (a retried request) must not add quantities twice.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. Why doesn't the cart store prices or totals?
2. How do you decide which discounts can be combined?
3. What must checkout check, even though the cart page just showed it?
4. A customer double-clicks "Pay". How do you avoid two orders?

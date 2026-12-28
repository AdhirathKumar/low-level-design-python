# Food Delivery (Swiggy) — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Food Delivery (Swiggy) in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in an order model

*Tests: snapshots, limits and states.*

Find **at least 4** problems.

```python
class Restaurant:
    def __init__(self, name, menu):
        self.name = name
        self.menu = menu                     # {item: {"price": .., "stock": ..}}

class Order:
    def __init__(self, customer):
        self.customer = customer
        self.items = []
        self.status = "cart"

    def add(self, restaurant, item, quantity):
        if restaurant.menu[item]["stock"] > 0:
            self.items.append((restaurant, item, quantity))

    def total(self):
        return sum(r.menu[i]["price"] * q for r, i, q in self.items)

    def place(self):
        for r, i, q in self.items:
            r.menu[i]["stock"] -= q
        self.status = "placed"

    def cancel(self):
        self.status = "cancelled"
```

> Hint: order 5 of something with a stock of 2. Raise a price after placing. Add food from two restaurants. Cancel, and look at the stock.

---

## Exercise 2 — Refactor status updates

*Tests: a table plus observers.*

```python
def update(order, new, sent):
    if new == "accepted" and order["status"] == "placed":
        order["status"] = "accepted"
        sent.append(("customer", "accepted"))
    elif new == "ready" and order["status"] == "accepted":
        order["status"] = "ready"
        sent.append(("partner", "ready for pickup"))
        sent.append(("customer", "ready"))
    elif new == "delivered" and order["status"] == "ready":
        order["status"] = "delivered"
        sent.append(("customer", "enjoy"))
        sent.append(("restaurant", "delivered"))
```

Refactor so that:
1. Allowed steps are a table, and an invalid step raises an error instead of being ignored.
2. Messages are configured as data: which status tells whom what.
3. Each order keeps a timeline of `(status, time)`, and `duration(a, b)` gives the time between two steps.
4. Adding a "picked_up" step means changing only the tables.

---

## Exercise 3 — Build delivery assignment

*Tests: matching with timing and refusals.*

1. A partner has a position on a line (a number), and is free or not. An order has the restaurant's position and the time when the food is ready.
2. A partner needs one minute per unit of distance. `Assigner.assign(order, now)` picks the partner with the lowest *waiting*: food waiting for the partner costs 2 per minute, a partner waiting for food costs 1.
3. A partner may refuse. Then ask the next best, and don't ask the same partner again for that order.
4. If nobody's left, the order goes to a queue. When a partner becomes free, the order that has been ready longest is offered first.
5. Return the chosen partner and the cost, so it can be tested.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. Why does an order copy the name and price of each item?
2. How do you make sure that only the right person can move an order on?
3. How is this different from a ride-sharing design?
4. When would you assign the delivery partner?

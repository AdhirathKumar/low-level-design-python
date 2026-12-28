# Food Delivery (Swiggy)

**Phase 4 · Weeks 7–8 — Intermediate Problems** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The problem

Design the core of a food delivery app.

1. Restaurants have menus. Items have prices and can be sold out.
2. A customer builds an order from **one** restaurant.
3. The order moves through its stages: placed, accepted, ready, picked up, delivered. It can be cancelled early.
4. When the food is ready, a delivery partner is assigned.
5. The customer, restaurant and partner each hear about the changes that concern them.

**Out of scope:** payment providers, maps, ratings, search.

> **Stop here and try it first.** Design and code it yourself in `practice/`, for 60 to 90 minutes. Then read on and compare. You'll learn far more from the differences than from reading the answer.

## Questions to ask first

- Until when can a customer cancel? *(Free until the restaurant accepts. After that, not at all.)*
- What if the price changes after ordering? *(The customer pays the price at the time of ordering.)*
- Who may do what? *(Only the restaurant accepts; only the assigned partner picks up.)*

## Finding the classes

| Class | Responsibility |
|---|---|
| `MenuItem`, `Restaurant` | What can be ordered now |
| `OrderLine` | Name, price and quantity **as ordered** |
| `Order` | Lines, total and the state machine |
| `AssignmentStrategy` | Chooses a partner |
| `OrderService` | The facade |
| Observers | Notifications per role |

```mermaid
stateDiagram-v2
    [*] --> Placed
    Placed --> Accepted : restaurant
    Placed --> Cancelled : customer or restaurant
    Accepted --> Ready : restaurant
    Ready --> PickedUp : partner
    PickedUp --> Delivered : partner
```

## The key decisions

**Copy the price into the order.** An `OrderLine` stores the name and price at that moment. If it only pointed to the menu item, changing the menu would change old orders and their invoices.

**A transition table that includes who.** Each step says which role may do it, so the rules live in one place:

```python
TRANSITIONS = {
    (Status.PLACED, Status.ACCEPTED): {Role.RESTAURANT},
    (Status.PLACED, Status.CANCELLED): {Role.CUSTOMER, Role.RESTAURANT},
    (Status.ACCEPTED, Status.READY): {Role.RESTAURANT},
    # ... one line per arrow in the diagram
}
```

**Notifications are observers.** `OrderService` doesn't know about SMS or push.

**Check the core:** close this file and explain why `OrderLine` doesn't refer to `MenuItem`.

---

## Going deeper

### How it differs from ride sharing

Both match a request with someone nearby and follow a state machine. Food delivery has **three** parties, a waiting time in the middle (cooking), and a cart. When interviewers ask both, they want to see that you notice this instead of copying the design.

### Follow-ups to expect

- **Assign the partner before the food is ready,** so nobody waits: start the search when the *remaining cooking time* equals the *partner's travel time*.
- **One partner, two orders:** the partner has a route with several stops.
- **Refund rules:** a strategy depending on who cancels and when.
- **Coupons:** see the E-commerce Cart topic.
- **Nobody accepts within 5 minutes:** cancel automatically and refund.

### Common mistakes

- Mixing up the cart and the order. A cart changes; an order is fixed.
- `if status == ...` in every method.
- Letting a cart contain items from two restaurants.

### Concurrency

"Two customers order the last portion" is the last-seat problem again: check and reduce the stock in one step.

### As a FastAPI service

`POST /orders`, then `POST /orders/{id}/accept` and so on. The role comes from the token through `Depends`, and the domain checks it again.

## Self-check

- [ ] Can I draw the states with the role for each step?
- [ ] Can I explain why prices are copied?
- [ ] Can I say what's different from ride sharing?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in an order model
2. Refactor status updates
3. Build delivery assignment
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

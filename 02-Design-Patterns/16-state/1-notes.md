# State

**Phase 2 · Week 4 — Behavioral Patterns** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

**State gives each state of an object its own class, so the object's behaviour changes when its state does.** It replaces `if self.status == ...` checks spread over every method.

## Start from what you know: order status

```python
@app.patch("/orders/{id}/cancel")
def cancel(id: int):
    order = get(id)
    if order.status == "shipped":
        raise HTTPException(409, "already shipped")
    order.status = "cancelled"
```

Every endpoint has its own version of this check. Sooner or later one forgets a case, and a delivered order gets cancelled.

## Step 1 — Draw the states first

```mermaid
stateDiagram-v2
    [*] --> Placed
    Placed --> Paid : pay
    Paid --> Shipped : ship
    Placed --> Cancelled : cancel
    Paid --> Cancelled : cancel
```

Every arrow is allowed. Everything else is refused. Always start with this picture in an interview.

## Step 2 — A transition table

For simple cases, a dictionary is enough:

```python
TRANSITIONS = {
    ("placed", "pay"): "paid",
    ("paid", "ship"): "shipped",
    ("placed", "cancel"): "cancelled",
    ("paid", "cancel"): "cancelled",
}

def next_state(state: str, action: str) -> str:
    try:
        return TRANSITIONS[(state, action)]
    except KeyError:
        raise ValueError(f"can't {action} when {state}") from None
```

All the rules are in one place.

## Step 3 — One class per state

When states also *behave* differently, use classes:

```python
class OrderState:                           # the default: refuse everything
    def pay(self, order: "Order") -> None:
        raise InvalidAction(f"can't pay when {type(self).__name__}")

    def cancel(self, order: "Order") -> None:
        raise InvalidAction(f"can't cancel when {type(self).__name__}")

class Placed(OrderState):
    def pay(self, order: "Order") -> None:
        order.state = Paid()

    def cancel(self, order: "Order") -> None:
        order.state = Cancelled()

class Paid(OrderState):
    def cancel(self, order: "Order") -> None:
        order.refund()                      # different behaviour, same action
        order.state = Cancelled()

class Cancelled(OrderState):
    pass                                    # inherits "refuse everything"
```

## Step 4 — The object delegates

```python
class Order:
    def __init__(self):
        self.state: OrderState = Placed()

    def pay(self) -> None:
        self.state.pay(self)

    def cancel(self) -> None:
        self.state.cancel(self)
```

No `if` in sight.

## Table or classes?

| Use | When |
|---|---|
| Enum + transition table | You only need to know what's allowed |
| State classes | Each state does something different |

**Check the core:** close this file and write a door (open, closed, locked) with either version.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### State vs Strategy

Same structure, different intent. With State, the object moves from one state to the next by itself. With Strategy, someone outside picks, and it usually stays.

### Where does state-specific data live?

Data needed only in one state can live in that state object: `Locked(until=...)`. Data that lasts across states belongs on the context.

### Sharing state objects

States with no data of their own can be shared: one `PLACED` object for all orders. That's Flyweight.

### Common mistakes

- **Letting outside code set the state directly.** Then any transition is possible.
- **Forgetting a transition out** of an error or timeout state, so the object gets stuck.
- **Updating the status before the work succeeds.** Charge first, then move to `Paid`.

### In interviews

- Vending machine, ATM, elevator, traffic light, order, document approval: draw the diagram, then code.
- Ask about invalid actions: ignore, or raise? Raising is usually safer.

### FastAPI connection

Turn `InvalidAction` into a `409 Conflict` with one exception handler. The routes then contain no status checks.

## Self-check

- [ ] Can I draw the state diagram for a vending machine?
- [ ] Can I implement it with a table and with classes?
- [ ] Can I explain State vs Strategy?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a media player
2. Refactor to a transition table
3. Build a vending machine
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

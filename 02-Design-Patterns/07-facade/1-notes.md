# Facade

**Phase 2 · Week 3 — Structural Patterns** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

**Facade gives one simple entry point to a group of classes that are awkward to use together.** The classes behind it still exist and still do the work.

## Start from what you know: the service layer

```python
@app.post("/orders")
def create_order(order: OrderIn):
    if not inventory.reserve(order.sku, order.quantity):
        raise HTTPException(409)
    payment = payments.charge(order.user_id, order.total)
    shipment = shipping.create_label(order.address)
    emails.send_confirmation(order.user_id, payment.id, shipment.tracking)
    return {"id": payment.id}
```

The route knows four subsystems, the order to call them in, and what to do if one fails. The mobile endpoint and the admin script need the same steps, so the code gets copied.

## Step 1 — One class, one method per task

```python
class OrderFacade:
    def __init__(self, inventory, payments, shipping, emails):
        self._inventory = inventory
        self._payments = payments
        self._shipping = shipping
        self._emails = emails

    def place(self, order) -> str:
        self._inventory.reserve(order.sku, order.quantity)
        payment_id = self._payments.charge(order.user_id, order.total)
        tracking = self._shipping.create_label(order.address)
        self._emails.confirm(order.user_id, tracking)
        return payment_id
```

The route becomes `facade.place(order)`. If you've written a service class, you've written a facade.

## Step 2 — Handle the messy parts in one place

What if the payment fails after stock was reserved? That's the facade's job:

```python
def place(self, order) -> str:
    self._inventory.reserve(order.sku, order.quantity)
    try:
        payment_id = self._payments.charge(order.user_id, order.total)
    except PaymentFailed:
        self._inventory.release(order.sku, order.quantity)     # undo step 1
        raise
    ...
```

Callers can't forget this step, because they never see it.

## When to use it

| Situation | Use |
|---|---|
| Several callers repeat the same sequence of calls | Facade |
| A library needs ten lines of setup for a common task | Facade |
| One class has the wrong interface | Adapter |
| One caller, two simple calls | Nothing: keep it inline |

**Check the core:** close this file and write a `HomeTheatre.watch(movie)` facade over a projector, speakers and lights.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### A facade doesn't lock the door

Code with unusual needs can still use the subsystems directly. The facade covers the common cases well; it shouldn't grow an option for every rare one.

### Avoiding the "god class"

A facade *coordinates*. If it starts calculating discounts or formatting emails, that logic belongs in a subsystem. When it has 20 methods, split it by task: `OrderFacade`, `ReturnsFacade`.

### Facade vs Mediator

Both sit in the middle. A facade is one-way: callers use the subsystems, which don't know about it. With a **Mediator**, the components know the mediator and talk to each other through it.

### Common mistakes

- **Creating the subsystems inside the facade,** so tests can't replace them. Pass them in.
- **Leaking subsystem types:** returning `StripeCharge` ties callers to the subsystem again.
- **Swallowing errors** and returning `None` or `False`, so callers can't tell what went wrong.

### In interviews

- The main class of most LLD problems is a facade: `ParkingLot.park(vehicle)` hides floors, spots and tickets.
- Say so: "`ParkingLot` is the facade; clients never deal with floors directly."

### FastAPI connection

Keep routes thin: parse the request, call one facade method, and turn domain errors into HTTP status codes. The facade shouldn't import `HTTPException`.

## Self-check

- [ ] Can I explain Facade using a FastAPI service class?
- [ ] Can I say what belongs in a facade and what doesn't?
- [ ] Can I tell Facade from Adapter and Mediator?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a trip-booking facade
2. Refactor a route that knows too much
3. Build a smart-home facade
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

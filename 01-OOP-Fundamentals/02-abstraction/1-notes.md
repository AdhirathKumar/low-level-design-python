# Abstraction

**Phase 1 · Week 1 — Core OOPs Concepts** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

**Abstraction means callers depend on *what* something does, not *how* it does it.** You define a small set of operations (an interface), and the messy details stay behind it.

You use this daily: `await client.get(url)` hides sockets, TLS and retries.

## Start from what you know: a FastAPI route

```python
@app.post("/checkout")
def checkout(order: Order):
    stripe.api_key = settings.stripe_key
    stripe.PaymentIntent.create(amount=order.total * 100, currency="inr")
    return {"status": "paid"}
```

It works, but the route knows Stripe's API, its key handling, and that it counts in paise. Switching to Razorpay means editing every route that charges money, and testing means faking Stripe.

## Step 1 — Name the operation

What does the route actually need? One thing: *charge this amount*. Write that down as an interface:

```python
from abc import ABC, abstractmethod

class PaymentGateway(ABC):
    @abstractmethod
    def charge(self, amount: int) -> str:
        """Charge the amount in rupees and return a payment id."""
```

`ABC` marks an abstract base class. `@abstractmethod` says "every subclass must provide this". You can't create one directly: `PaymentGateway()` raises `TypeError`.

## Step 2 — Hide each provider behind it

```python
class StripeGateway(PaymentGateway):
    def charge(self, amount: int) -> str:
        return f"stripe-{amount * 100}"      # paise are Stripe's detail, hidden here

class RazorpayGateway(PaymentGateway):
    def charge(self, amount: int) -> str:
        return f"razorpay-{amount}"
```

If a subclass forgets `charge`, Python refuses to create it. You find out at creation, not in the middle of a payment.

## Step 3 — Depend on the interface

```python
class Checkout:
    def __init__(self, gateway: PaymentGateway):
        self._gateway = gateway

    def pay(self, amount: int) -> str:
        return self._gateway.charge(amount)

Checkout(StripeGateway()).pay(500)
Checkout(RazorpayGateway()).pay(500)         # Checkout didn't change
```

`Checkout` works with gateways that don't exist yet. That's the payoff.

## Which tool when

| You want… | Use |
|---|---|
| A contract your own classes must follow, checked at creation | `ABC` + `@abstractmethod` |
| A contract for classes you don't control, checked by a type checker | `typing.Protocol` |
| Shared code plus a contract | `ABC` with some normal methods |
| Only one implementation, and no second one in sight | No interface yet |

**Check the core:** close this file and write an interface with two implementations and one caller that works with both.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### `Protocol`: interfaces without inheritance

```python
from typing import Protocol

class Notifier(Protocol):
    def send(self, message: str) -> None: ...

class SlackNotifier:                         # doesn't inherit from anything
    def send(self, message: str) -> None:
        print(message)

def alert(notifier: Notifier) -> None:
    notifier.send("disk full")
```

`SlackNotifier` fits because it has the right method. This is duck typing that a type checker such as mypy can verify. Nothing is enforced at runtime.

### Leaky abstractions

An interface leaks when callers still need to know what's behind it:

- **Names or parameters from one provider:** `charge(stripe_token)`.
- **Provider errors escaping:** callers write `except StripeError`. Translate them into your own `PaymentFailed`.
- **`isinstance` checks in the caller:** "if it's Stripe, multiply by 100".

### Common mistakes

- **An interface for everything.** One implementation and no test double needed? A plain class is fine.
- **Fat interfaces.** If implementers write `raise NotImplementedError` for some methods, split the interface.
- **Forgetting to inherit from `ABC`.** Without it, `@abstractmethod` does nothing.

### In interviews

- Start with the interfaces: "Pricing will vary, so I'll put it behind a `PricingStrategy`."
- Say what the abstraction buys: a new provider is a new class, with no edits to existing code.
- **Abstraction vs encapsulation:** abstraction hides *complexity* behind an interface; encapsulation protects an object's *data*.

### FastAPI connection

`Depends(get_gateway)` is where the concrete class gets chosen. Annotate the parameter as `PaymentGateway`, and tests can swap in a fake through `app.dependency_overrides`.

## Self-check

- [ ] Can I explain abstraction in two sentences, using a payment or storage example?
- [ ] Do I know when Python raises an error for a missing abstract method?
- [ ] Can I choose between `ABC` and `Protocol`, and say why?
- [ ] Can I spot a leaky abstraction?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a storage interface
2. Refactor a function that knows too much
3. Build a key-value cache with swappable backends
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

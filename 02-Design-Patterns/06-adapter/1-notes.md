# Adapter

**Phase 2 · Week 3 — Structural Patterns** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

**Adapter makes a class you can't change fit the interface your code expects.** Think of a travel plug: the socket and the charger stay as they are.

## Start from what you know: third-party clients

```python
class StripeClient:                     # their library
    def create_charge(self, amount_cents, currency): ...

class RazorpayClient:                   # another library
    def make_payment(self, options): ...
```

Different method names, different arguments, different errors. You don't want your checkout code to know any of that.

## Step 1 — The interface *you* want

```python
class PaymentGateway(ABC):
    @abstractmethod
    def pay(self, rupees: int) -> str: ...
```

Design it for your code, not to look like either library.

## Step 2 — One adapter per library

```python
class StripeAdapter(PaymentGateway):
    def __init__(self, client: StripeClient):
        self._client = client                    # wraps the original

    def pay(self, rupees: int) -> str:
        result = self._client.create_charge(rupees * 100, "inr")
        return result["id"]

class RazorpayAdapter(PaymentGateway):
    def __init__(self, client: RazorpayClient):
        self._client = client

    def pay(self, rupees: int) -> str:
        return self._client.make_payment({"amount": rupees * 100}).payment_id
```

The adapter **translates**: method names, units, argument shapes and return values.

## Step 3 — Translate the errors too

```python
def pay(self, rupees: int) -> str:
    try:
        result = self._client.create_charge(rupees * 100, "inr")
    except StripeError as error:
        raise PaymentFailed(str(error)) from error
    return result["id"]
```

If `StripeError` escapes, every caller still depends on Stripe.

```mermaid
classDiagram
    PaymentGateway <|-- StripeAdapter
    PaymentGateway <|-- RazorpayAdapter
    StripeAdapter o-- StripeClient
    RazorpayAdapter o-- RazorpayClient
```

## When to use it

| Situation | Use |
|---|---|
| Useful class, wrong interface, and you can't change it | Adapter |
| You own both classes | Change one of them |
| Several classes that are awkward to use together | Facade |

**Check the core:** close this file and adapt two imaginary SMS libraries to one `SmsSender` interface.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### Object adapter vs class adapter

The version above *holds* the client: an **object adapter**. A **class adapter** inherits from both: `class StripeAdapter(PaymentGateway, StripeClient)`. That exposes all of Stripe's methods too, so prefer holding.

### Adapting a function

If the interface has one method, a function will do:

```python
def legacy_as_pay(client):
    return lambda rupees: client.create_charge(rupees * 100, "inr")["id"]
```

### Adapter, Facade, Decorator, Proxy

They all wrap something. The purpose differs:

| Pattern | Interface | Purpose |
|---|---|---|
| Adapter | Changes it | Make it fit |
| Facade | New, simpler one | Hide many classes |
| Decorator | Same | Add behaviour |
| Proxy | Same | Control access |

### Common mistakes

- **Business rules in the adapter.** A discount calculated in `StripeAdapter` is missing from Razorpay.
- **Exposing the wrapped client** "just in case". Callers will use it.
- **Forgetting units:** rupees vs paise, seconds vs milliseconds, UTC vs local time.

### In interviews

- Payment gateways, notification providers and map services are the usual examples.
- Mention that the adapter is where you test unit and error translation.

### FastAPI connection

Wrap an external API's `httpx` client in an adapter and inject the interface with `Depends`. Routes never see the provider's URLs, field names or status codes.

## Self-check

- [ ] Can I name four things an adapter translates?
- [ ] Can I explain why the original exception shouldn't escape?
- [ ] Can I tell Adapter from Facade and Decorator?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a weather adapter
2. Refactor provider checks out of the caller
3. Build a unified log source
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

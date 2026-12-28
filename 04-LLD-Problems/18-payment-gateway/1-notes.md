# Payment Gateway

**Phase 4 · Weeks 9–10 — Advanced Problems** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The problem

Design the payment part of a shop, which works with several providers.

1. A payment is created for an order, with an amount and a method: card, UPI, wallet.
2. It's sent to a provider such as Stripe or Razorpay. If one is down, another is used.
3. A customer is **never charged twice** for the same order, even after retries.
4. The provider reports the result later through a **webhook**, sometimes twice or out of order.
5. Payments can be refunded, fully or in part.

**Out of scope:** storing card data (leave that to the provider), accounting.

> **Stop here and try it first.** Design and code it yourself in `practice/`, for 60 to 90 minutes. Then read on and compare. You'll learn far more from the differences than from reading the answer.

## Questions to ask first

- Is the result known at once? *(Often not. "Pending" is a real state.)*
- Who decides which provider is used? *(Rules: method, cost, availability. They'll change.)*
- Are partial refunds needed? *(Yes, several per payment.)*

## The states

```mermaid
stateDiagram-v2
    [*] --> Created
    Created --> Pending : sent to a provider
    Pending --> Succeeded
    Pending --> Failed
    Succeeded --> Refunded : everything refunded
```

## Finding the classes

| Class | Responsibility |
|---|---|
| `Payment` | Amount, status, refunds: protects its own rules |
| `Provider` (interface) | Charge, refund, look up. One **adapter** per provider |
| `RoutingStrategy` | In which order are providers tried? |
| `PaymentService` | The facade: pay, webhook, refund |
| Idempotency store | Key → the payment created for it |

## The key decisions

**Idempotency keys.** The client sends a unique key with each attempt to pay. If the same key arrives again, return the *existing* payment instead of creating a second one. This covers double clicks, client retries and lost responses.

**The most important question: did it fail, or don't we know?**

| Result | Meaning | What to do |
|---|---|---|
| Declined | The provider said no | Tell the customer |
| Not reachable | The request never arrived | Try another provider ✅ |
| Timeout | It *may* have been charged | Stay **pending** and ask later. **Never** switch providers ❌ |

Switching to another provider after a timeout is the classic way to charge someone twice.

**Webhooks are only news.** They can arrive twice, late, or be forged. Check the signature, and ignore what doesn't change the state any more.

**Money is `int` in the smallest unit.**

**Check the core:** close this file and explain why a timeout is handled differently from "not reachable".

---

## Going deeper

### Reconciliation

A pending payment without a webhook must not stay open forever. A job asks the provider for the status after a few minutes. Once a day, the full list is compared with the provider's.

### Follow-ups to expect

- **Circuit breaker:** after several failures, don't call a provider for a while. Exercise 3.
- **Authorise now, capture on shipping:** two more states.
- **Retries of refunds:** each refund needs its own key.
- **An audit trail:** store each change of state and never delete it. See the Event Sourcing topic.

### Common mistakes

- `float` for money.
- A bare `except` around the charge, which then tries the next provider.
- Storing or logging card numbers. Use the provider's token.
- Marking a payment as successful because the browser came back to the "success" page. Only the provider's answer counts.

### Concurrency

Two requests with the same key can arrive at the same moment. Finding and creating must be one step: a lock here, a unique constraint on the key in a database.

### As a FastAPI service

`POST /payments` with an `Idempotency-Key` header. `POST /webhooks/stripe` checks the signature on the **raw** body, answers quickly with `200`, and does the work in the background.

## Self-check

- [ ] Can I explain idempotency keys?
- [ ] Can I say what to do after a timeout, and why?
- [ ] Can I name three problems with webhooks?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a payment flow
2. Refactor provider selection
3. Build a circuit breaker
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

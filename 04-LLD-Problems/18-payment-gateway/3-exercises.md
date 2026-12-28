# Payment Gateway — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Payment Gateway in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a payment flow

*Tests: finding ways to lose money.*

Find **at least 4** problems.

```python
class Payments:
    def __init__(self, providers):
        self.providers = providers          # objects with charge(amount) and refund(amount)
        self.payments = {}

    def pay(self, order_id, amount):
        for provider in self.providers:
            try:
                provider.charge(amount)
                self.payments[order_id] = {"amount": amount, "status": "paid",
                                           "provider": provider}
                return "paid"
            except Exception:
                continue
        return "failed"

    def webhook(self, order_id, status):
        self.payments[order_id]["status"] = status

    def refund(self, order_id, amount):
        payment = self.payments[order_id]
        payment["provider"].refund(amount)
        payment["status"] = "refunded"
```

> Hint: let the first provider charge the card and *then* time out. Call `pay` twice. Send the webhooks "paid" and then an old "pending". Refund 100 three times on a payment of 100.

---

## Exercise 2 — Refactor provider selection

*Tests: rules as data.*

```python
def choose(method, amount, country, down):
    if method == "upi":
        if "razorpay" not in down:
            return "razorpay"
        return "paytm" if "paytm" not in down else None
    if country != "IN":
        return "stripe" if "stripe" not in down else None
    if amount > 100000:
        if "stripe" not in down:
            return "stripe"
    if "razorpay" not in down:
        return "razorpay"
    return "stripe" if "stripe" not in down else None
```

Refactor so that:
1. Each provider describes what it supports: methods, countries, and its fee as a percentage plus a fixed amount.
2. Selection strategies return an ordered list: `Cheapest`, and `Preferred` with a list of `(condition, provider names)` rules.
3. Providers that are down, or can't handle the payment, are left out in one place.
4. `Preferred` can reproduce the results of the original.

---

## Exercise 3 — Build a circuit breaker

*Tests: the State pattern, for reliability.*

1. **Closed:** calls go through. After 3 failures in a row, it opens. A success resets the count.
2. **Open:** calls are refused immediately with `CircuitOpen`, without contacting the provider.
3. **Half open:** after 30 seconds, *one* call is let through as a test. If it succeeds, the breaker closes; if not, it opens again for 30 seconds.
4. Only errors that say something about the provider count: a declined card doesn't.
5. Other calls are refused while the test call is running, also with threads. Time is passed in.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. What is an idempotency key, and who creates it?
2. The provider doesn't answer within 10 seconds. What do you do?
3. What can go wrong with webhooks?
4. Which patterns do you use, and for what?

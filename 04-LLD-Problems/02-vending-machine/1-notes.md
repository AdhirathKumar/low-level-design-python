# Vending Machine

**Phase 4 · Week 6 — Easy Problems** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The problem

Design a vending machine.

1. It has slots, such as `A1`. Each slot has a product, a price and a count.
2. A user inserts coins and notes, selects a slot, and gets the product and change.
3. The user can cancel and get the money back.
4. It refuses a sale if the slot is empty, the money isn't enough, or it can't give exact change.
5. Staff can refill slots and collect the cash.

**Out of scope:** card payments, temperature control, hardware.

> **Stop here and try it first.** Design and code it yourself in `practice/`, for 60 to 90 minutes. Then read on and compare. You'll learn far more from the differences than from reading the answer.

## Questions to ask first

- Which coins and notes? *(1, 2, 5, 10, 20, 50.)*
- After a failed selection, is the money kept? *(Yes, the user can choose something else or cancel.)*
- Can the machine use the coins just inserted to give change? *(Yes.)*

## Start with the states

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> HasMoney : insert
    HasMoney --> HasMoney : insert
    HasMoney --> Idle : cancel
    HasMoney --> Idle : select, sale done
```

With only two states and few differences, you don't need a class per state here: "has money" is simply `credit > 0`. The State topic shows the version with classes. Say this in the interview; choosing *not* to use a pattern is also a design decision.

## Finding the classes

| Class | Responsibility |
|---|---|
| `Slot` | Product, price, count |
| `CashBox` | Counts coins, works out change |
| `VendingMachine` | The facade: insert, select, cancel, refill |

## The key decisions

**Count coins, not only a total.** A machine holding a single 50 has 50 in value but can't give 5 back. `CashBox` keeps `{coin: count}`.

**Check everything, then change everything.** `select()` runs all its checks first: slot, stock, credit and change. Only then does it change anything, so a failure never leaves half a sale.

```python
change = self._cash.plan_change(self._credit - slot.price)   # may raise, changes nothing
slot.count -= 1
self._cash.remove(change)
self._credit = 0
```

**Making change.** Taking the largest coin first ("greedy") is simple but can fail when coins are limited. To give 60 from one 50 and three 20s, greedy takes the 50 and is stuck, while 3 × 20 works. The example tries smaller amounts of a coin when the larger choice doesn't work out.

**Check the core:** close this file and explain why `select()` checks everything before changing anything.

---

## Going deeper

### Follow-ups to expect

- **Card payment:** a `PaymentMethod` strategy; cash is one of them.
- **Low stock alerts:** an Observer that's told when a count drops below a limit.
- **More states** (maintenance, out of service): now State classes begin to pay off.
- **Discounts:** a pricing strategy between the slot and the sale.

### Common mistakes

- Storing prices as `float`. Use whole units or `Decimal`.
- Taking the user's money when the sale fails.
- Forgetting that change can be impossible.
- Letting staff collect the cash while a customer has credit.

### Is a lock needed?

One person uses a machine at a time, so usually no. If it's controlled remotely as well (refill, price change), put a lock around each public method.

### As a FastAPI service

A fleet of machines would report sales and stock to an API. The sale itself stays on the machine, so that it works without a network.

## Self-check

- [ ] Can I explain why a total isn't enough to give change?
- [ ] Can I show an example where greedy change fails?
- [ ] Can I say when State classes would be worth it?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a vending machine
2. Refactor nested checks
3. Build a change calculator
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

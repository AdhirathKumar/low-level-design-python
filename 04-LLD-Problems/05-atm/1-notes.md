# ATM

**Phase 4 · Week 6 — Easy Problems** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The problem

Design a cash machine.

1. A user inserts a card and enters a PIN. Three wrong PINs block the card.
2. They can check the balance and withdraw cash.
3. The machine pays out in 2000, 500 and 100 notes, and only if it can make the exact amount.
4. The account must not be charged if the cash can't be paid out.
5. The card is returned at the end, or when the user cancels.

**Out of scope:** deposits, transfers, receipts, card hardware.

> **Stop here and try it first.** Design and code it yourself in `practice/`, for 60 to 90 minutes. Then read on and compare. You'll learn far more from the differences than from reading the answer.

## Questions to ask first

- Does the PIN counter reset after a correct PIN? *(Yes.)*
- Is there a daily limit? *(Yes, per account.)*
- What if the bank can't be reached? *(Show an error and return the card.)*

## The states

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> CardInserted : insert card
    CardInserted --> Authenticated : correct PIN
    CardInserted --> Idle : 3 wrong PINs, card blocked
    Authenticated --> Authenticated : balance, withdraw
    Authenticated --> Idle : eject
    CardInserted --> Idle : eject
```

Here State classes are worth it: the same button does different things, or is refused, in each state.

## Finding the classes

| Class | Responsibility |
|---|---|
| `ATM` | The facade, holds the current state |
| `Idle`, `CardInserted`, `Authenticated` | What's allowed now |
| `Bank` (interface) | PINs, balances, withdrawals: another system |
| `CashDispenser` | Notes, and whether an amount is possible |

**The ATM isn't the bank.** It asks the bank through an interface. That keeps account rules out of the machine, and lets tests use a fake bank.

## The key decision: the order of a withdrawal

Two systems must agree: the bank's balance and the notes in the machine. Think about what happens if step 2 fails in each order:

| Order | If the second step fails |
|---|---|
| Pay out, then charge | The user has free money |
| Charge, then pay out | The user lost money, but we can refund |

So the sequence is:

1. **Plan** the notes. If it's impossible, stop. Nothing has changed.
2. **Charge** the account. If the bank refuses, stop. Nothing has changed.
3. **Pay out.** If the hardware fails, **refund**.

```python
notes = self.dispenser.plan(amount)       # may raise, changes nothing
self.bank.withdraw(card, amount)          # may raise, changes nothing here
try:
    self.dispenser.pay_out(notes)
except HardwareError:
    self.bank.refund(card, amount)
    raise
```

**Check the core:** close this file and explain why "charge, then pay out" is the safer order.

---

## Going deeper

### Chain of Responsibility for the notes

Many textbooks use one handler per note: 2000, then 500, then 100. The Chain of Responsibility topic builds it. With notes where each is a multiple of the next, taking the largest first works, unless a note runs out in a way that blocks the exact amount. With 500 and 200 notes it can fail, as in the Vending Machine topic.

### Follow-ups to expect

- **Power fails between charging and paying out:** write a record *before* each step, and check unfinished ones at startup.
- **The refund call fails:** store it and retry. Give each withdrawal an id, so that a retry can't refund twice (**idempotency**).
- **New transactions** (deposit, transfer): one class per transaction type.

### Common mistakes

- Storing or logging the PIN. The ATM passes it to the bank and forgets it.
- Counting PIN attempts in the ATM. The user could try three times at each machine; the count belongs to the bank.
- Telling the user which part was wrong: "the account doesn't exist" helps attackers.

### Concurrency

The same account can be used at two machines at once. The balance check and the withdrawal must be one step, inside the bank.

### As a FastAPI service

The *bank* side is the service: `POST /withdrawals` with an `Idempotency-Key` header. The states stay in the machine.

## Self-check

- [ ] Can I draw the states?
- [ ] Can I explain the order of a withdrawal, and the refund?
- [ ] Can I say what belongs to the bank and not to the ATM?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a withdrawal
2. Refactor transactions into classes
3. Build a withdrawal that survives failures
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

# ATM — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick ATM in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a withdrawal

*Tests: money and failure.*

Find **at least 4** problems.

```python
class ATM:
    def __init__(self, accounts, notes):
        self.accounts = accounts          # {card: {"pin": .., "balance": ..}}
        self.notes = notes                # {value: count}
        self.card = None
        self.tries = 0

    def login(self, card, pin):
        self.card = card
        if self.accounts[card]["pin"] != pin:
            self.tries += 1
            if self.tries == 3:
                return "blocked"
            return "wrong pin"
        return "ok"

    def withdraw(self, amount):
        account = self.accounts[self.card]
        account["balance"] -= amount
        paid = {}
        for value in self.notes:
            count = min(amount // value, self.notes[value])
            self.notes[value] -= count
            paid[value] = count
            amount -= count * value
        if amount > 0:
            return None
        return paid
```

> Hint: log in with a wrong PIN, then withdraw. Withdraw more than the balance. Withdraw 150 with only 100 notes. Let two different people each type one or two wrong PINs.

---

## Exercise 2 — Refactor transactions into classes

*Tests: open/closed for new menu items.*

```python
def run(kind, account, amount=0, target=None):
    if kind == "balance":
        return account["balance"]
    elif kind == "withdraw":
        if amount > account["balance"]:
            raise ValueError("insufficient")
        account["balance"] -= amount
        account["log"].append(("withdraw", amount))
        return account["balance"]
    elif kind == "deposit":
        account["balance"] += amount
        account["log"].append(("deposit", amount))
        return account["balance"]
    elif kind == "transfer":
        if amount > account["balance"]:
            raise ValueError("insufficient")
        account["balance"] -= amount
        target["balance"] += amount
        account["log"].append(("transfer", amount))
        return account["balance"]
```

Refactor so that:
1. Each transaction is a class with `execute()`.
2. `Account` protects its balance and writes its own log.
3. A daily withdrawal limit applies to withdrawals and transfers, and is written once.
4. Adding "change PIN" edits no existing transaction.

---

## Exercise 3 — Build a withdrawal that survives failures

*Tests: refunds, retries and idempotency.*

1. `Bank.withdraw(request_id, amount)` and `Bank.refund(request_id)` can each be called again with the same id without any extra effect.
2. `Withdrawal(bank, dispenser, journal)` writes to the journal *before* each step: `started`, `charging`, `paying`, `done`, `refunded`.
3. If the dispenser fails, refund. If the refund call fails too, keep it for later.
4. `recover()` reads the journal after a restart. A withdrawal that stopped at `charging` is refunded, because no cash was paid out. One that stopped at `paying` goes to a "check by hand" list.
5. Test with a bank that charges the account and *then* loses the connection.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. Why does the ATM charge the account before paying out?
2. Why does State fit better here than in the vending machine?
3. Where should wrong PINs be counted?
4. The power fails right after the account was charged. What happens?

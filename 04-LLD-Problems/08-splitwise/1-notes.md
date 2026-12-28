# Splitwise / Expense Sharing

**Phase 4 · Weeks 7–8 — Intermediate Problems** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The problem

Design an app where friends share expenses.

1. A user adds an expense: who paid, how much, and who takes part.
2. Expenses are split **equally**, by **exact amounts**, or by **percentages**.
3. Everyone can see who owes whom.
4. Users can settle a debt, fully or in part.
5. The app can **simplify** debts, so that a group needs fewer payments.

**Out of scope:** real payments, currencies, receipts.

> **Stop here and try it first.** Design and code it yourself in `practice/`, for 60 to 90 minutes. Then read on and compare. You'll learn far more from the differences than from reading the answer.

## Questions to ask first

- What happens with 100 split by 3? *(Nobody loses a rupee: 34 + 33 + 33.)*
- Can the payer be left out of the split? *(Yes.)*
- Are balances per group, or overall? *(Per group.)*

The first question shows the interviewer that you think about money properly.

## Finding the classes

| Class | Responsibility |
|---|---|
| `Expense` | Who paid, the total, and each person's share |
| `SplitStrategy` | Turns a total and participants into shares |
| `Group` | The facade: expenses, settlements, balances |
| `simplify()` | Turns balances into a short list of payments |

## The key decisions

**Money in the smallest unit, as `int`.** `0.1 + 0.2` isn't `0.3` in floating point. Store paise, or use `Decimal`.

**Shares must always add up to the total.** That's the rule every split strategy must keep:

```python
base, extra = divmod(total, len(people))
# the first `extra` people pay one more: 100 / 3 -> 34, 33, 33
```

Check it once, when an expense is created, so that a faulty strategy can't damage the balances.

**One balance per person.** Positive means others owe them, negative means they owe. For each expense, the payer gets `+total` and every participant gets `-share`. All balances together are always **zero**, which is a great test.

**Simplifying debts.** Only the balances matter, not who originally owed whom. Take the person who owes most and the one who is owed most, let the first pay the second as much as possible, and repeat. Two heaps make it fast. For `n` people it needs at most `n - 1` payments.

**Check the core:** close this file and calculate the balances when A pays 90 for A, B and C.

---

## Going deeper

### Is that the minimum number of payments?

No, not always. Finding the true minimum is NP-hard: you'd have to look for subsets of people whose balances cancel out. The simple method is close enough, and saying so honestly is a strong answer.

### Follow-ups to expect

- **Split by shares** ("I drank two"): a new strategy.
- **Edit or delete an expense:** calculate balances from the list of expenses instead of storing them, or add a reversing entry.
- **Who owes whom, without simplifying:** keep a balance per *pair* of people as well.
- **Notifications:** an Observer on new expenses.

### Common mistakes

- `total / n` with floats, so that shares don't add up.
- `if split_type == "EQUAL"` inside the expense manager.
- Percentages that don't add up to 100 being accepted.

### Concurrency

Two people adding expenses at once must not lose an update. Use a lock per group. In a database, insert the expense and its shares in one transaction, and calculate balances with `SUM`.

### As a FastAPI service

`POST /groups/{id}/expenses`, `GET /groups/{id}/balances`, `POST /groups/{id}/settlements`. The request body can be a Pydantic union with `split_type` as the discriminator.

## Self-check

- [ ] Can I split 100 by 3 without losing money?
- [ ] Can I explain why balances add up to zero?
- [ ] Can I explain how debts are simplified, and its limits?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in expense sharing
2. Refactor split types
3. Build pairwise debts
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

# Event Sourcing Model

**Phase 4 · Weeks 9–10 — Advanced Problems** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The problem

Design a bank account system that keeps its **full history**.

1. Don't store the balance. Store what happened: opened, deposited, withdrawn.
2. The current state is calculated from these events.
3. Events are never changed or deleted.
4. You can ask: "What was the balance on 1 March?"
5. It stays fast with thousands of events per account.
6. Two changes at the same time must not overwrite each other.

**Out of scope:** distribution over several databases, user interface.

> **Stop here and try it first.** Design and code it yourself in `practice/`, for 60 to 90 minutes. Then read on and compare. You'll learn far more from the differences than from reading the answer.

## Start from what you know: Git

Git stores commits, and your files are the result of applying them. You can go back to any point, see who changed what, and undo something by adding a new commit. Event sourcing does that with your data.

## The usual way, compared

| | Store the state | Store the events |
|---|---|---|
| Database | `balance = 70` | `+100`, `-30` |
| "Why is it 70?" | Unknown | Read the list |
| Fix a mistake | Change the row | Add a correcting event |
| Read the current state | Trivial | Replay, or use a projection |
| Complexity | Low | **Clearly higher** |

Say the last line out loud in an interview. For most data, storing the state is the right choice.

## Finding the classes

| Class | Responsibility |
|---|---|
| Events | Frozen dataclasses in the past tense: `MoneyDeposited` |
| `Account` | **Decides** which events may happen, and **applies** events to its state |
| `EventStore` | Appends events per account, checks the version |
| `Projection` | Builds a table for reading, from the events |
| `Snapshot` | A saved state, so not everything must be replayed |

## The key decision: deciding and applying are separate

```python
def withdraw(self, amount: int) -> None:         # decide: may refuse
    if amount > self.balance:
        raise InsufficientFunds
    self._record(MoneyWithdrawn(amount))

def _apply(self, event: Event) -> None:          # apply: never refuses
    match event:
        case MoneyWithdrawn(amount):
            self.balance -= amount
```

When you replay old events, only `_apply` runs. It must not check rules: **the event has already happened**. If the overdraft rule changes tomorrow, old events are still true.

## Two changes at the same time

Everyone who changes an account says which version they've seen. If the store has a newer one, it refuses:

```python
if len(stream) != expected_version:
    raise ConcurrencyError
```

The caller loads the account again, and decides again. This is **optimistic locking**.

**Check the core:** close this file and explain why `_apply` contains no checks.

---

## Going deeper

### Snapshots

An account with 100,000 events is slow to load. Every 100 events, save the state together with its version. To load: take the snapshot, and apply only the events after it. Snapshots are a cache: you can always delete them.

### Projections

"All accounts with more than 1 million" can't be answered from single event lists. A projection reads every event and keeps a table that suits the question. You can add a new one later, and fill it from the whole history. It may be a moment behind the store (*eventual consistency*).

### Changing events

Events live forever, but code changes. Never change a stored event. Convert old versions when reading (*upcasting*). Exercise 2 does this.

### Follow-ups to expect

- **Transfers:** two accounts, so two streams. A process manager reacts to `TransferStarted`, and compensates if the second step fails.
- **Privacy law:** "delete my data", but events can't be deleted. Encrypt personal data with a key per person, and delete the key.

### Common mistakes

- Events that describe commands: `Withdraw` instead of `MoneyWithdrawn`.
- Events that are too technical: `BalanceChanged(70)` has lost the reason.
- Sending emails in `_apply`. Each replay would send them again.

### As a FastAPI service

`POST /accounts/{id}/withdrawals` loads, decides and appends. On a `ConcurrencyError` it tries again a few times, then returns `409`. `GET` endpoints read from projections.

## Self-check

- [ ] Can I explain deciding vs applying?
- [ ] Can I explain what the version is for?
- [ ] Can I name two reasons *not* to use event sourcing?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in an event-sourced account
2. Refactor old event versions
3. Build a shopping cart with events
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

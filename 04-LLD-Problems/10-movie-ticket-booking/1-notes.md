# Movie Ticket Booking

**Phase 4 · Weeks 7–8 — Intermediate Problems** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The problem

Design a service for booking cinema seats.

1. A cinema has screens. A show is a film on a screen at a time.
2. Users see the seat map of a show and choose seats.
3. Chosen seats are **held for 5 minutes** while the user pays.
4. If payment succeeds, the seats are booked. If it fails or time runs out, they're free again.
5. **No seat is ever sold twice.**

**Out of scope:** search, reviews, payment providers, snacks.

> **Stop here and try it first.** Design and code it yourself in `practice/`, for 60 to 90 minutes. Then read on and compare. You'll learn far more from the differences than from reading the answer.

## Questions to ask first

- How long is a hold? *(5 minutes, configurable.)*
- If one of three chosen seats is taken, do they get the other two? *(No. All or none.)*
- Do seats have different prices? *(Yes, by type.)*

## The three states of a seat

```mermaid
stateDiagram-v2
    [*] --> Available
    Available --> Held : hold
    Held --> Booked : confirm, paid in time
    Held --> Available : time runs out or release
```

Without the *held* state you have two bad choices: sell a seat that someone is paying for, or charge a user and then tell them that it's gone.

## Finding the classes

| Class | Responsibility |
|---|---|
| `Seat` | Row, number, type: a value object |
| `Show` | Film, time, and the status of every seat |
| `Hold` | Who holds which seats, until when |
| `Booking` | The confirmed result |
| `BookingService` | The facade: hold, pay, confirm |

**Seat status belongs to the `Show`, not to the `Seat`.** Seat A1 exists once, but it can be free at 6 pm and booked at 9 pm. This is the "book vs copy" idea from the Library problem again.

## The key decisions

**One lock per show.** Checking and holding all the seats is one step. Different shows don't block each other.

**Holds expire on their own.** Don't start a timer per hold. Store `expires_at`, and treat a hold as gone when that time has passed. Nothing has to run for a seat to become free:

```python
def _is_free(self, seat: Seat, now: float) -> bool:
    if seat in self._booked:
        return False
    hold = self._held.get(seat)
    return hold is None or hold.expires_at <= now
```

**Payment happens outside the lock.** It may take seconds. Hold (locked), pay (not locked), confirm (locked). `confirm` checks again that the hold is still valid.

**Check the core:** close this file and explain why there are three steps rather than one.

---

## Going deeper

### Payment succeeds, but the hold has expired

It will happen. Options: refund automatically; or stop the payment from starting when little time is left; or extend the hold once when payment begins. Have an answer ready: it's the most likely follow-up.

### Follow-ups to expect

- **Pricing** by seat type, day or demand: a Strategy.
- **"Best available" seats:** a seat selection strategy. Exercise 3.
- **A live seat map:** an Observer that pushes changes over a WebSocket.
- **A waiting list** when the show is sold out: a queue that's told when a hold expires.

### Several servers

- **Database:** a unique constraint on `(show_id, seat_id)` in the bookings table. Whatever goes wrong elsewhere, the second insert fails.
- **Redis** for holds: `SET show:1:A1 user42 NX EX 300`. `NX` means only if it doesn't exist, and `EX` lets it expire.

### Common mistakes

- Taking seats one by one, so that two users each get half of what they want, and both fail.
- Storing the status on `Seat`.
- Holding the lock during payment.
- Allowing `confirm` twice. Make it idempotent.

### As a FastAPI service

`POST /shows/{id}/holds` gives a hold id and its expiry time. `POST /holds/{id}/confirm` books. Taken seats return `409`, an expired hold `410`.

## Self-check

- [ ] Can I draw the states of a seat?
- [ ] Can I explain why holds need no timer?
- [ ] Can I explain what stops a double booking across servers?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in seat booking
2. Refactor ticket pricing
3. Build "best available" seats
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

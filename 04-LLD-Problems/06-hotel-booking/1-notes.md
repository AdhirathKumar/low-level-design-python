# Hotel Booking

**Phase 4 · Week 6 — Easy Problems** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The problem

Design the booking system for one hotel.

1. Rooms have a type (single, double, suite) and a nightly price.
2. Guests search for free rooms by type and dates.
3. They book a room for a range of nights.
4. **The same room must never be booked twice for the same night.**
5. Bookings can be cancelled. Cancelling late costs money.
6. Guests check in and check out.

**Out of scope:** payments, reviews, several hotels.

> **Stop here and try it first.** Design and code it yourself in `practice/`, for 60 to 90 minutes. Then read on and compare. You'll learn far more from the differences than from reading the answer.

## Questions to ask first

- Does the guest pick a room or a type? *(A type. The system assigns the room.)*
- Can one guest leave and another arrive on the same day? *(Yes.)*
- Do prices change by date? *(Yes: weekends cost more.)*

The second question decides your overlap check, so ask it early.

## The heart of it: overlapping dates

A stay from the 1st to the 3rd uses the **nights** of the 1st and 2nd. The room is free on the 3rd. So treat ranges as **start included, end not included**. Two stays overlap when each one starts before the other ends:

```python
def overlaps(self, other: "Stay") -> bool:
    return self.check_in < other.check_out and other.check_in < self.check_out
```

Memorise that line. It replaces a list of special cases, and `<` rather than `<=` is what allows same-day changeover.

## Finding the classes

| Class | Responsibility |
|---|---|
| `Stay` | A date range: a value object with `overlaps` and `nights` |
| `Room` | Number and type |
| `Booking` | Guest, room, stay, status |
| `PricingStrategy` | The price of a stay |
| `Hotel` | The facade: search, book, cancel, check in, check out |

`Stay` is worth its own class: validation ("check-out must be after check-in") and overlap are written once and tested alone.

## The key decision: check and book in one step

A search result is only a snapshot. Between searching and booking, someone else may take the room. `book()` must **search again and assign under one lock**.

**Check the core:** close this file and write `overlaps`, then test it with stays that touch.

---

## Going deeper

### Follow-ups to expect

- **Hold a room while the guest pays:** a temporary hold with an expiry time. The Movie Ticket Booking topic builds this.
- **Overbooking on purpose:** allow a few per cent more bookings than rooms *per type*, and assign rooms at check-in.
- **Many rooms and bookings:** keep each room's bookings sorted by date and find neighbours with `bisect`.
- **Cancellation rules:** a Strategy: flexible, moderate, non-refundable.

### Assign the room now or later?

Assigning at booking time is simple. Assigning at check-in is more flexible: guests can be moved around to fill gaps. If you do it later, count rooms per type and night instead.

### Common mistakes

- Using `datetime` with times for nights. Use `date`; hotels think in nights.
- Allowing `check_in == check_out`.
- Deleting cancelled bookings. Keep them with a status, for refunds and reports.

### Several servers

Databases can enforce the rule. PostgreSQL has an exclusion constraint that forbids overlapping ranges for the same room. Then no application bug can double-book.

### As a FastAPI service

`GET /availability?type=double&from=...&to=...` and `POST /bookings`. If the room is gone by then, return `409`.

## Self-check

- [ ] Can I write the overlap check and explain the `<`?
- [ ] Can I explain why `book()` must search again?
- [ ] Can I add a cancellation policy without editing `Hotel`?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a booking check
2. Refactor cancellation rules
3. Build availability by night
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

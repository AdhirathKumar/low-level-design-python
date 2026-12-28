# Hotel Booking — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Hotel Booking in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a booking check

*Tests: date ranges.*

Find **at least 4** problems. Days are plain numbers here.

```python
class Hotel:
    def __init__(self, rooms):
        self.rooms = rooms
        self.bookings = []

    def is_free(self, room, start, end):
        for b in self.bookings:
            if b["room"] == room:
                if b["start"] <= start <= b["end"] or b["start"] <= end <= b["end"]:
                    return False
        return True

    def book(self, guest, start, end):
        for room in self.rooms:
            if self.is_free(room, start, end):
                self.bookings.append({"room": room, "guest": guest,
                                      "start": start, "end": end})
                return room

    def cancel(self, guest):
        for b in self.bookings:
            if b["guest"] == guest:
                self.bookings.remove(b)
```

> Hint: with 5 to 7 booked, try 7 to 9, and then 4 to 8. Try a stay from 9 to 3. Cancel a guest with two bookings in a row.

---

## Exercise 2 — Refactor cancellation rules

*Tests: Strategy with dates.*

```python
def refund(price, plan, days_before):
    if plan == "flexible":
        if days_before >= 1:
            return price
        return price // 2
    elif plan == "moderate":
        if days_before >= 5:
            return price
        elif days_before >= 1:
            return price // 2
        return 0
    elif plan == "non_refundable":
        return 0
```

Refactor so that:
1. The rules are data: a list of `(days_before, percent)` steps per policy.
2. One class handles every policy above.
3. Steps in the wrong order, or percentages outside 0 to 100, are refused at creation.
4. A policy can describe itself, e.g. `"100% until 5 days before, 50% until 1 day before, then 0%"`.

---

## Exercise 3 — Build availability by night

*Tests: another data model for the same problem.*

Rooms are assigned at check-in, so bookings only need a free room of the right *type* on every night.

1. `Inventory({"double": 2})` has `reserve(kind, start, end)`, `release(kind, start, end)` and `free(kind, start, end)`: the lowest number of free rooms on any night of the stay.
2. `reserve` takes all the nights or none.
3. Releasing more than was reserved is an error and changes nothing.
4. `first_available(kind, nights, start, search_days)` returns the first start day with enough free nights in a row, or `None`.
5. It's safe with many threads.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. When do two date ranges overlap?
2. How do you prevent double booking, on one server and on many?
3. Should the room be assigned at booking or at check-in?
4. A guest searches, waits ten minutes and clicks "book". What can go wrong?

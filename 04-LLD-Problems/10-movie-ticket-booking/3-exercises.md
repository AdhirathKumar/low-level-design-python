# Movie Ticket Booking — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Movie Ticket Booking in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in seat booking

*Tests: holds, time and partial failure.*

Find **at least 4** problems.

```python
class Show:
    def __init__(self, seats):
        self.status = {s: "free" for s in seats}
        self.held_at = {}

    def hold(self, user, seats, now):
        for s in seats:
            if self.status[s] != "free":
                return False
            self.status[s] = "held"
            self.held_at[s] = now
        return True

    def confirm(self, user, seats, now):
        for s in seats:
            if now - self.held_at[s] > 300:
                self.status[s] = "free"
                return False
            self.status[s] = "booked"
        return True

    def free_seats(self):
        return [s for s, st in self.status.items() if st == "free"]
```

> Hint: hold A2, then let someone else ask for A1 and A2. Wait an hour without confirming. Let user B confirm user A's seats.

---

## Exercise 2 — Refactor ticket pricing

*Tests: independent price rules.*

```python
def ticket_price(seat_type, weekday, hour, age, count):
    price = {"regular": 200, "recliner": 450}[seat_type]
    if weekday >= 5:
        price += 50
    if hour < 12:
        price = price * 80 // 100
    if age < 12:
        price = price // 2
    elif age >= 60:
        price = price * 70 // 100
    total = price * count
    if count >= 10:
        total = total * 90 // 100
    return total
```

Refactor so that:
1. Rules per ticket and rules per order are separate, and each rule is its own object.
2. An order can mix seat types and ages.
3. The order of the rules is visible in one place, and results for a uniform order stay the same.
4. Add "every fifth ticket is free (the cheapest)" without editing an existing rule.

---

## Exercise 3 — Build "best available" seats

*Tests: a seat selection strategy.*

1. A hall is a dict from row to number of seats; row `A` is closest to the screen. `taken` is a set of `(row, number)`.
2. `best_block(hall, taken, count)` returns `count` neighbouring seats in one row, or `None`.
3. Prefer the block whose centre is closest to the ideal place: the middle of the row, two thirds back. Rows and seats count equally.
4. Never leave a **single** free seat between the block and a taken seat or the wall, unless there's no other choice.
5. For groups that don't fit in one row, `best_split` uses as few rows as possible.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. Why do seats need a "held" state?
2. How do holds expire without a timer?
3. How do you guarantee that no seat is sold twice, on many servers?
4. The payment succeeds a second after the hold expires. What do you do?

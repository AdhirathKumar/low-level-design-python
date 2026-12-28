# Parking Lot — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Parking Lot in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a small parking lot

*Tests: reviewing a design an interviewer might show you.*

Find **at least 4** problems.

```python
class Spot:
    def __init__(self, number, size):
        self.number = number
        self.size = size
        self.vehicle = None

class Lot:
    def __init__(self, spots):
        self.spots = spots
        self.tickets = {}

    def park(self, number, size, hour):
        for spot in self.spots:
            if spot.vehicle is None and spot.size == size:
                spot.vehicle = number
                ticket = len(self.tickets) + 1
                self.tickets[ticket] = (spot, hour)
                return ticket

    def leave(self, ticket, hour):
        spot, start = self.tickets[ticket]
        spot.vehicle = None
        return (hour - start) * 30
```

> Hint: park a car when only truck spots are free. Leave after 0 hours. Leave twice with the same ticket, with someone else parked there in between.

---

## Exercise 2 — Refactor pricing rules

*Tests: Strategy and composition.*

```python
def fee(kind, hours, weekend, member):
    if kind == "bike":
        price = hours * 10
    elif kind == "car":
        price = hours * 30
        if hours > 5:
            price = 5 * 30 + (hours - 5) * 20
    if weekend:
        price = price * 150 // 100
    if member:
        price = price * 90 // 100
    return price
```

Refactor so that:
1. Hourly rates, reduced long-stay rates, the weekend charge and the member discount are separate pieces.
2. They can be combined in any order without editing existing classes.
3. An unknown vehicle type gives a clear error.
4. Results are the same as before. Then add a daily maximum as one new class.

---

## Exercise 3 — Build pluggable spot allocation

*Tests: a common follow-up question.*

1. `AllocationStrategy.choose(free_spots, size)` returns a spot or `None`. It must not change anything.
2. `Nearest`: lowest floor, then lowest number, among the spots that fit.
3. `BestFit`: the smallest size that fits, then nearest.
4. `SpreadOut`: the floor with the most free spots that fit, then the lowest number.
5. A `Floors` class uses any strategy, is safe with many threads, and has `take(size)` and `release(spot)`. Releasing a spot that's already free is an error.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. Walk through what happens when a car arrives.
2. How do you stop two gates giving out the same spot?
3. How would you add electric charging spots?
4. How does your design change with three servers?

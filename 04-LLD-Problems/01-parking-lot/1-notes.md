# Parking Lot

**Phase 4 · Week 6 — Easy Problems** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The problem

Design a parking lot with several floors.

1. Spots come in sizes: bike, car, truck. A vehicle may use a spot of its own size or larger.
2. On entry, the system picks a spot and gives a ticket.
3. On exit, it calculates the fee from the time parked and frees the spot.
4. When nothing fits, entry is refused.
5. Several gates work at the same time.

**Out of scope:** payment providers, reservations, a user interface.

> **Stop here and try it first.** Design and code it yourself in `practice/`, for 60 to 90 minutes. Then read on and compare. You'll learn far more from the differences than from reading the answer.

## Questions to ask first

- Can a bike use a car spot? *(Yes, if no bike spot is free.)*
- How is the fee calculated? *(Per started hour, by vehicle type. It may change.)*
- Which spot should be chosen? *(The smallest that fits, lowest floor first. It may change.)*

"It may change" is your hint to use a Strategy.

## Finding the classes

| Class | Responsibility |
|---|---|
| `Vehicle` | Number and size |
| `Spot` | Knows its size and who's in it |
| `Ticket` | Which vehicle, which spot, since when |
| `PricingStrategy` | Turns a stay into a fee |
| `ParkingLot` | The facade: `park()` and `leave()` |

```mermaid
classDiagram
    ParkingLot o-- Spot
    ParkingLot o-- PricingStrategy
    ParkingLot ..> Ticket : issues
    Ticket --> Vehicle
    Ticket --> Spot
```

## The key decisions

**Sizes as an `IntEnum`.** Then "does it fit?" is one comparison: `spot.size >= vehicle.size`.

**Free spots in a heap per size.** Searching every spot on each entry is O(n). A heap ordered by `(floor, number)` gives the nearest free spot in O(log n):

```python
for size in Size:                                 # smallest first
    if size >= vehicle.size and self._free[size]:
        spot = heapq.heappop(self._free[size])
```

**Pricing is a Strategy.** Weekend rates or a free first hour become new classes.

**A lock around "find and take".** Two gates must not pick the same spot. Finding a spot and taking it must be one step.

**The clock is passed in.** `park(vehicle, now)` can be tested without waiting an hour.

**Check the core:** close this file and list the five classes with one sentence each.

---

## Going deeper

### Follow-ups to expect

- **Electric charging spots:** another attribute on `Spot`, and an allocation rule. Don't create a class per combination.
- **Different allocation rules** (nearest to the lift): move the choice into an `AllocationStrategy`.
- **A display of free spots per floor:** keep counters, or use an Observer that updates the display.
- **Lost ticket:** look up the active ticket by vehicle number, so keep a second index.

### Common mistakes

- Making `ParkingLot` a Singleton without a reason. You may need two, and tests will fight over it.
- Subclassing `Spot` per type (`BikeSpot`, `CarSpot`) when only a size differs.
- Trusting the ticket twice: leaving with a used ticket must fail.
- Using `float` for money.

### Several servers

A lock in memory isn't enough. Let the database decide: `UPDATE spots SET vehicle = ? WHERE id = ? AND vehicle IS NULL`, and check that one row changed.

### As a FastAPI service

`POST /tickets` calls `park()`, and `POST /tickets/{id}/exit` calls `leave()`. `LotFull` becomes a `409`.

## Self-check

- [ ] Can I name the classes and what each one is responsible for?
- [ ] Can I explain why find-and-take needs one lock?
- [ ] Can I add a weekend price without editing `ParkingLot`?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a small parking lot
2. Refactor pricing rules
3. Build pluggable spot allocation
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

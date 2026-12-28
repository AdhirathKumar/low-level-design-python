# Ride Sharing (Uber) — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Ride Sharing (Uber) in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a ride service

*Tests: states, matching and cleaning up.*

Find **at least 4** problems.

```python
class Driver:
    def __init__(self, name, x):
        self.name, self.x, self.free = name, x, True

class Rides:
    def __init__(self, drivers):
        self.drivers = drivers

    def request(self, rider, x):
        best = min(self.drivers, key=lambda d: d.x - x)
        if best.free:
            best.free = False
            return {"rider": rider, "driver": best, "status": "accepted"}
        return None

    def start(self, trip):
        trip["status"] = "started"

    def complete(self, trip):
        trip["status"] = "completed"
        trip["driver"].free = True

    def cancel(self, trip):
        trip["status"] = "cancelled"
```

> Hint: put drivers at 0 and 9 and request a ride at 8. Request a second ride while the first driver is busy. Cancel, and check the driver. Complete a cancelled trip.

---

## Exercise 2 — Refactor fare calculation

*Tests: combining price rules.*

```python
def fare(kind, km, minutes, night, surge, coupon):
    if kind == "bike":
        total = 20 + 5 * km + 1 * minutes
    elif kind == "auto":
        total = 30 + 9 * km + 1 * minutes
    elif kind == "sedan":
        total = 60 + 14 * km + 2 * minutes
    if night:
        total = total * 125 // 100
    total = total * surge // 100
    if coupon == "FLAT50":
        total = max(0, total - 50)
    elif coupon == "HALF":
        total = total - min(total // 2, 100)
    return total
```

Refactor so that:
1. Vehicle prices are data. Night, surge and coupons are separate, combinable pieces.
2. The total never drops below a minimum fare, whatever the coupon.
3. The rider can see a breakdown: a list of `(label, amount)` lines that adds up to the total.
4. Without a minimum fare, results are the same as before.

---

## Exercise 3 — Build a driver index with a grid

*Tests: fast nearby search.*

1. `DriverGrid(cell_size)` with `update(driver, x, y)` and `remove(driver)`. Updating a driver who moves to another cell removes them from the old one.
2. `nearest(x, y, count, max_distance)` returns the closest drivers in order, looking only at cells that could contain them.
3. The result must be correct at cell borders: a driver in the next cell may be closer than one in the same cell.
4. Prove it: for 2,000 random drivers and 50 searches, the results match a simple full scan, and far fewer drivers are examined.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. How do you match a rider with a driver?
2. Two riders request the same driver at the same moment. What happens?
3. Which patterns do you use here, and for what?
4. The interviewer says "now for ten million users". What changes?

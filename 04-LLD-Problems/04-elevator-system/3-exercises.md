# Elevator System — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Elevator System in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in an elevator

*Tests: following state through a simulation.*

Find **at least 4** problems.

```python
class Elevator:
    def __init__(self):
        self.floor = 0
        self.stops = []

    def request(self, floor):
        self.stops.append(floor)

    def step(self):
        target = self.stops[0]
        if self.floor < target:
            self.floor += 1
        elif self.floor > target:
            self.floor -= 1
        if self.floor == target:
            self.stops.pop(0)
            return f"open {self.floor}"

class Controller:
    def __init__(self, elevators):
        self.elevators = elevators

    def call(self, floor):
        best = self.elevators[0]
        for e in self.elevators:
            if e.floor - floor < best.floor - floor:
                best = e
        best.request(floor)
        return best
```

> Hint: request floors 5, 1, 4 and count the steps. Request the same floor twice. Step with no requests. Compare elevators on floors 0 and 9 for a call on 8.

---

## Exercise 2 — Refactor the scheduling rule

*Tests: Strategy inside a running system.*

```python
def next_stop(floor, direction, stops, mode):
    if mode == "fifo":
        return stops[0]
    elif mode == "nearest":
        return min(stops, key=lambda s: abs(s - floor))
    elif mode == "scan":
        ahead = [s for s in stops if (s - floor) * direction > 0]
        return min(ahead or stops, key=lambda s: abs(s - floor))
```

Refactor so that:
1. Each rule is a class with the same interface.
2. A `simulate(strategy, start, stops)` function returns the visiting order and the total floors travelled.
3. Compare the three rules for start 5 and stops `[9, 1, 6, 4]`.
4. No strategy crashes when there are no stops.

---

## Exercise 3 — Build an elevator that respects direction

*Tests: the detail the simple version skips.*

1. `hall_call(floor, direction)` and `car_call(floor)` are kept separately.
2. Moving up, the elevator stops for car calls and *up* hall calls. It passes *down* calls, except at the highest floor it needs to reach. The same applies in the other direction.
3. `step()` moves one floor or opens the doors, and returns the floor when it opens.
4. From floor 0 with a car call to 6, a *down* call on 3 and an *up* call on 4, the doors open at 4, 6, 3.
5. With nothing to do, the elevator is idle and `step()` changes nothing.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. How does an elevator decide where to go next?
2. How does the system choose which elevator answers a call?
3. What is starvation, and does your design have it?
4. How would you add an elevator that serves only even floors?

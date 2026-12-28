# Elevator System

**Phase 4 · Week 6 — Easy Problems** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The problem

Design the software for a building with several elevators.

1. On each floor, people press **up** or **down** (a *hall call*).
2. Inside, they press a floor (a *car call*).
3. The system decides which elevator answers a hall call.
4. An elevator serves stops in a sensible order, without turning around for each new request.
5. Doors open at each stop.

**Out of scope:** weight sensors, emergency mode, motor control.

> **Stop here and try it first.** Design and code it yourself in `practice/`, for 60 to 90 minutes. Then read on and compare. You'll learn far more from the differences than from reading the answer.

## Questions to ask first

- How many elevators and floors? *(Any number: make it configurable.)*
- What does "sensible order" mean? *(Keep going in one direction while there are stops ahead, then turn.)*
- How do we simulate time? *(In steps: each `step()` moves one floor or opens the doors.)*

Asking for a step-based simulation makes the problem testable, and avoids threads and `sleep`.

## Finding the classes

| Class | Responsibility |
|---|---|
| `Direction` | Up, down or idle |
| `Elevator` | Its floor, direction and stops; moves one step at a time |
| `DispatchStrategy` | Chooses an elevator for a hall call |
| `Building` | The facade: hall calls, car calls, `step()` |

## The key decision: which stop next?

First come, first served is terrible: floors 1, 9, 2, 8 would mean driving up and down for ages. Real elevators use **SCAN**: keep going in the current direction as long as there's a stop ahead, then turn around.

```python
def _next_direction(self) -> Direction:
    above = any(stop > self.floor for stop in self._stops)
    below = any(stop < self.floor for stop in self._stops)
    if self.direction is Direction.UP and above:
        return Direction.UP
    if self.direction is Direction.DOWN and below:
        return Direction.DOWN
    if above:
        return Direction.UP
    return Direction.DOWN if below else Direction.IDLE
```

A `set` of stops is enough, and pressing a button twice changes nothing.

## Choosing the elevator

Picking the nearest one ignores direction: an elevator one floor away but moving in the other direction isn't close. The example calculates how many floors each would travel before it arrives, and picks the smallest. It's a Strategy, because the rule is the part most likely to change.

**Check the core:** close this file and explain SCAN with stops 3, 7 and 1 from floor 4, going up.

---

## Going deeper

### Up and down matter

If you press *down* on floor 5 while an elevator is passing upwards, it shouldn't stop for you yet. The example simplifies this: a hall call is just a stop. Exercise 3 keeps the directions apart. Mention the simplification in an interview.

### Follow-ups to expect

- **Express elevators** that skip floors: an elevator knows which floors it serves, and the dispatcher skips those that can't help.
- **Peak hours:** another dispatch strategy, such as sending idle elevators to the ground floor in the morning.
- **Overweight:** the elevator refuses to move, which is a good reason for State classes.
- **Displays:** an Observer that's told when the floor changes.

### Common mistakes

- Putting the dispatch rule into `Elevator`. An elevator shouldn't know about the others.
- One thread per elevator with `sleep`. It's hard to test and rarely asked for.
- **Starvation:** always serving the nearest stop can leave a far one waiting forever. SCAN avoids that.

### Concurrency

If buttons are pressed from several threads, protect the stops with one lock per elevator, or put the calls in a `queue.Queue` that the simulation loop reads.

### As a FastAPI service

Not a typical web service. An API might show the status of each elevator, with updates over a WebSocket.

## Self-check

- [ ] Can I explain SCAN, and why first come, first served is bad?
- [ ] Can I say which class decides what?
- [ ] Can I explain why "nearest" isn't always the best choice?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in an elevator
2. Refactor the scheduling rule
3. Build an elevator that respects direction
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

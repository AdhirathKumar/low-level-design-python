# Ride Sharing (Uber)

**Phase 4 · Weeks 7–8 — Intermediate Problems** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The problem

Design the core of a ride-hailing app.

1. Drivers go online, go offline and update their location.
2. A rider requests a ride from A to B and gets a fare estimate.
3. The system matches a nearby driver, who may accept or decline.
4. The trip goes through its stages: requested, accepted, started, completed, or cancelled.
5. The rider and driver are told about each change.

**Out of scope:** payments, maps and routes, ratings.

> This problem is asked in **both** LLD and HLD rounds. In an LLD round, stay with classes, states and matching inside one process. In an HLD round, the topic is location updates at scale, geo-indexes and services. Ask which one they want.

> **Stop here and try it first.** Design and code it yourself in `practice/`, for 60 to 90 minutes. Then read on and compare. You'll learn far more from the differences than from reading the answer.

## Questions to ask first

- How is a driver chosen? *(The nearest one, but it may change.)*
- What if the driver declines? *(Ask the next one.)*
- Is the fare fixed at the request? *(Yes. It can include surge pricing.)*

## Finding the classes

| Class | Responsibility |
|---|---|
| `Rider`, `Driver` | Identity; a driver also has a location and availability |
| `Trip` | The state machine: allowed transitions and their times |
| `MatchingStrategy` | Puts candidate drivers in order |
| `FareStrategy` | Calculates the price |
| `RideService` | The facade |
| Listeners | Get told about changes (Observer) |

```mermaid
stateDiagram-v2
    [*] --> Requested
    Requested --> Accepted : driver accepts
    Accepted --> Started : pickup
    Started --> Completed : drop-off
    Requested --> Cancelled
    Accepted --> Cancelled
```

## The key decisions

**The trip protects its own state.** All transitions go through one method with a table. "Complete a trip that never started" is impossible by design.

**Two strategies: matching and fares.** Both change often, and for different reasons.

**Reserving a driver is check-then-act.** Two riders may both find the same nearest driver. Taking the driver must be one step:

```python
def try_reserve(self) -> bool:
    with self._lock:
        if not self._available:
            return False
        self._available = False
        return True
```

The service goes through the candidates in order and takes the first one it can reserve.

**Check the core:** close this file and draw the trip's states from memory.

---

## Going deeper

### Finding nearby drivers fast

Checking every driver is O(n). Divide the map into **cells** and keep the set of drivers per cell. To search, look at the rider's cell and its neighbours, then go further out if needed. Real systems use geohashes, or hexagons (H3). Exercise 3 builds the simple version.

### Follow-ups to expect

- **Surge pricing:** a fare strategy that wraps another one.
- **Different vehicle types:** filter candidates before ranking them.
- **The driver doesn't answer:** a time limit, then the next candidate.
- **Shared rides:** a trip then has several riders and a list of stops. That's a real change to the model, so say so.

### Common mistakes

- Setting `trip.status = "completed"` from outside.
- Forgetting to free the driver after a cancellation.
- Calling listeners while holding a lock.

### Several servers

The driver's availability must live in a shared store. An atomic operation such as Redis `SET driver:42 trip:7 NX EX 15` reserves a driver for 15 seconds, and frees them automatically if nothing happens.

### As a FastAPI service

`POST /rides`, `POST /rides/{id}/accept`, and a WebSocket for location and status.

## Self-check

- [ ] Can I separate the LLD part from the HLD part?
- [ ] Can I explain how double-booking a driver is prevented?
- [ ] Can I add a "highest rated driver first" rule without editing `RideService`?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a ride service
2. Refactor fare calculation
3. Build a driver index with a grid
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

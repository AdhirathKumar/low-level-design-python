# Observer

**Phase 2 · Week 4 — Behavioral Patterns** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

**Observer lets one object announce that something happened, and any number of others react,** without the announcer knowing who they are.

## Start from what you know: webhooks

You give GitHub a URL. When someone pushes, GitHub calls every registered URL. GitHub doesn't know what your handler does, and adding a second handler changes nothing on their side.

## Step 1 — The problem

```python
class Order:
    def ship(self):
        self.status = "shipped"
        EmailService().send(self)
        Analytics().track(self)
        Warehouse().update(self)        # every new reaction edits Order
```

## Step 2 — Subscribe and notify

```python
from collections.abc import Callable

class Order:
    def __init__(self, order_id: str):
        self.order_id = order_id
        self._observers: list[Callable[[str], None]] = []

    def subscribe(self, observer: Callable[[str], None]) -> None:
        self._observers.append(observer)

    def ship(self) -> None:
        for observer in tuple(self._observers):     # a copy: see "Common mistakes"
            observer(self.order_id)

order = Order("A1")
order.subscribe(lambda order_id: print(f"email about {order_id}"))
order.ship()
```

`Order` knows only that observers can be called. In Python an observer can be any callable, so a function is often enough.

## Step 3 — The textbook version

Interviewers often draw it with interfaces:

```python
class Observer(ABC):
    @abstractmethod
    def update(self, order_id: str) -> None: ...
```

```mermaid
classDiagram
    Subject o-- Observer : notifies
    Observer <|-- EmailObserver
    Observer <|-- AnalyticsObserver
```

## Push or pull?

| | Observer receives | Good when |
|---|---|---|
| Push | The data: `update(price)` | All observers need the same small data |
| Pull | The subject: `update(stock)` | Observers need different things |

**Check the core:** close this file and write a `Thermometer` that notifies two different observers.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### One observer fails

If the email observer raises, the ones after it never run. Decide on a policy. The usual one: catch, log, and carry on.

### Forgotten subscriptions

The subject holds a reference to each observer, so an observer you've finished with stays in memory and keeps reacting. Provide `unsubscribe()`. Returning an "unsubscribe" function from `subscribe()` is a neat way.

### Observer vs pub/sub

| | Observer | Pub/sub |
|---|---|---|
| Who knows whom | The subject holds its observers | Both sides know only a broker |
| Where | Inside one process | Often across services: Kafka, Redis |
| Timing | Usually immediate | Usually later, through a queue |

### Common mistakes

- **Changing the list while looping over it.** An observer that unsubscribes itself makes the loop skip the next one. Loop over a copy.
- **Notifying before the state has changed.** Observers then read old data.
- **Chains of updates:** A notifies B, which changes A, which notifies B…

### In interviews

- Uses: stock prices, order status, auction bids, notification systems, game scores.
- Say what happens when an observer is slow: put events in a queue and handle them on a worker.

### FastAPI connection

`BackgroundTasks` runs work after the response, but the route still names each task. An in-process event bus lets the route publish `OrderShipped`, with handlers registered at startup.

## Self-check

- [ ] Can I explain who knows about whom?
- [ ] Can I explain why the loop uses a copy of the list?
- [ ] Can I explain Observer vs pub/sub?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in an auction
2. Refactor hard-wired reactions
3. Build an event bus
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

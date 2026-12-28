"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. observers is a class attribute, shared by every auction.
#   2. bid() notifies before updating highest, so observers see the old value.
#   3. unsubscribe() during the loop changes the list being looped over, so
#      the next observer is skipped.
# ---------------------------------------------------------------------------
class BidObserver(ABC):
    @abstractmethod
    def update(self, auction: "Auction") -> None: ...


class Auction:
    def __init__(self) -> None:
        self.highest = 0
        self._observers: list[BidObserver] = []

    def subscribe(self, observer: BidObserver) -> None:
        self._observers.append(observer)

    def unsubscribe(self, observer: BidObserver) -> None:
        self._observers.remove(observer)

    def bid(self, amount: int) -> None:
        if amount <= self.highest:
            return
        self.highest = amount
        for observer in tuple(self._observers):
            observer.update(self)


class OneTimeWatcher(BidObserver):
    def __init__(self) -> None:
        self.seen: list[int] = []

    def update(self, auction: Auction) -> None:
        self.seen.append(auction.highest)
        auction.unsubscribe(self)


# ---------------------------------------------------------------------------
# Exercise 2: signup announces, observers react
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class UserSignedUp:
    name: str
    referred_by: str | None = None


class SignupService:
    def __init__(self) -> None:
        self.users: list[str] = []
        self.failures: list[Exception] = []
        self._observers: list[Callable[[UserSignedUp], None]] = []

    def subscribe(self, observer: Callable[[UserSignedUp], None]) -> None:
        self._observers.append(observer)

    def signup(self, name: str, referred_by: str | None = None) -> None:
        self.users.append(name)
        event = UserSignedUp(name, referred_by)
        for observer in tuple(self._observers):
            try:
                observer(event)
            except Exception as error:
                self.failures.append(error)


class WelcomeEmails:
    def __init__(self, outbox: list[str]) -> None:
        self._outbox = outbox

    def __call__(self, event: UserSignedUp) -> None:
        self._outbox.append(f"welcome {event.name}")


class ReferralThanks:
    def __init__(self, outbox: list[str]) -> None:
        self._outbox = outbox

    def __call__(self, event: UserSignedUp) -> None:
        if event.referred_by:
            self._outbox.append(f"thanks {event.referred_by}")


class SignupCounter:
    def __init__(self) -> None:
        self.count = 0

    def __call__(self, event: UserSignedUp) -> None:
        self.count += 1


# ---------------------------------------------------------------------------
# Exercise 3: event bus
# ---------------------------------------------------------------------------
Handler = Callable[[object], None]


class EventBus:
    def __init__(self) -> None:
        self._subscriptions: list[tuple[type, Handler]] = []

    def subscribe(self, event_type: type, handler: Handler) -> Callable[[], None]:
        subscription = (event_type, handler)
        self._subscriptions.append(subscription)

        def unsubscribe() -> None:
            # Compare by identity: the same handler may be subscribed twice.
            self._subscriptions = [s for s in self._subscriptions if s is not subscription]

        return unsubscribe

    def publish(self, event: object) -> int:
        handlers = [handler for kind, handler in self._subscriptions if isinstance(event, kind)]
        for handler in handlers:
            handler(event)
        return len(handlers)


class OrderEvent:
    pass


class OrderShipped(OrderEvent):
    pass


def main() -> None:
    print("Exercise 1: both watchers see the new bid")
    auction, first, second = Auction(), OneTimeWatcher(), OneTimeWatcher()
    auction.subscribe(first)
    auction.subscribe(second)
    auction.bid(100)
    auction.bid(200)
    assert first.seen == second.seen == [100]
    print(f"  {first.seen} {second.seen}")

    print("\nExercise 2: one failing observer doesn't stop the rest")
    outbox: list[str] = []
    counter = SignupCounter()

    def broken(event: UserSignedUp) -> None:
        raise RuntimeError("analytics is down")

    service = SignupService()
    for observer in (WelcomeEmails(outbox), broken, counter, ReferralThanks(outbox)):
        service.subscribe(observer)
    service.signup("asha", referred_by="ravi")
    assert outbox == ["welcome asha", "thanks ravi"] and counter.count == 1
    print(f"  outbox={outbox}, failures={service.failures}")

    print("\nExercise 3: event bus")
    bus, log = EventBus(), []
    stop = bus.subscribe(OrderShipped, lambda event: log.append("shipped"))
    bus.subscribe(OrderEvent, lambda event: log.append("any order event"))
    assert bus.publish(OrderShipped()) == 2 and bus.publish(OrderEvent()) == 1
    stop()
    stop()
    assert bus.publish(OrderShipped()) == 1
    print(f"  {log}")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. What does the subject know about its observers?
   Only that they can be called, or that they have an update() method. It
   doesn't know what they do or how many there are, so new reactions don't
   change it.

2. Observer vs pub/sub?
   In Observer the subject holds its observers and calls them directly, in
   one process. In pub/sub, publishers and subscribers know only a broker,
   and delivery is often through a queue and across services.

3. One observer raises?
   It shouldn't stop the others or undo the subject's change. I'd catch and
   log per observer. If the reaction must not be lost, I'd use a queue with
   retries instead.

4. How can it leak memory?
   The subject keeps a reference to each observer. If a short-lived observer
   never unsubscribes from a long-lived subject, it can't be freed. Provide
   unsubscribe, or hold weak references.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

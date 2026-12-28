"""Notification System in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

import heapq
import itertools
from abc import ABC, abstractmethod
from dataclasses import dataclass, field


class TemporaryError(Exception):
    """Worth trying again."""


class PermanentError(Exception):
    """Trying again won't help."""


class Channel(ABC):
    name: str

    @abstractmethod
    def send(self, user: str, text: str) -> None: ...


class ConsoleChannel(Channel):
    def __init__(self, name: str) -> None:
        self.name = name

    def send(self, user: str, text: str) -> None:
        print(f"    [{self.name} to {user}] {text}")


class FlakyChannel(ConsoleChannel):
    """Fails a number of times before it works."""

    def __init__(self, name: str, failures: int) -> None:
        super().__init__(name)
        self._failures = failures

    def send(self, user: str, text: str) -> None:
        if self._failures > 0:
            self._failures -= 1
            raise TemporaryError("provider timeout")
        super().send(user, text)


@dataclass(frozen=True)
class Kind:
    name: str
    template: str
    priority: int = 5           # lower goes first
    required: bool = False      # users can't switch these off


@dataclass(frozen=True)
class Notification:
    notification_id: str
    user: str
    kind: Kind
    data: dict[str, str]


class Preferences:
    def __init__(self, default: set[str]) -> None:
        self._default = default
        self._choices: dict[tuple[str, str], set[str]] = {}

    def choose(self, user: str, kind: Kind, channels: set[str]) -> None:
        self._choices[(user, kind.name)] = channels

    def channels(self, user: str, kind: Kind) -> set[str]:
        chosen = self._choices.get((user, kind.name), self._default)
        return self._default if kind.required and not chosen else chosen


@dataclass(order=True)
class Delivery:
    """One notification on one channel. Sorted by time, priority, then order."""

    not_before: float
    priority: int
    number: int
    channel: Channel = field(compare=False)
    user: str = field(compare=False)
    text: str = field(compare=False)
    attempts: int = field(default=0, compare=False)


class NotificationService:
    MAX_ATTEMPTS = 3
    FIRST_DELAY = 1.0

    def __init__(self, channels: list[Channel], preferences: Preferences) -> None:
        self._channels = {channel.name: channel for channel in channels}
        self._preferences = preferences
        self._queue: list[Delivery] = []
        self._numbers = itertools.count()
        self._seen: set[str] = set()
        self.dead: list[Delivery] = []

    def notify(self, notification: Notification, now: float) -> int:
        """Queue the deliveries and return at once."""
        if notification.notification_id in self._seen:
            return 0
        text = notification.kind.template.format(**notification.data)  # fails early
        self._seen.add(notification.notification_id)
        names = sorted(self._preferences.channels(notification.user, notification.kind))
        for name in names:
            heapq.heappush(self._queue, Delivery(
                now, notification.kind.priority, next(self._numbers),
                self._channels[name], notification.user, text,
            ))
        return len(names)

    def run_due(self, now: float) -> None:
        """What a worker does: send everything that's due at this moment."""
        while self._queue and self._queue[0].not_before <= now:
            delivery = heapq.heappop(self._queue)
            delivery.attempts += 1
            try:
                delivery.channel.send(delivery.user, delivery.text)
            except TemporaryError:
                self._retry(delivery, now)
            except PermanentError:
                self.dead.append(delivery)

    def _retry(self, delivery: Delivery, now: float) -> None:
        if delivery.attempts == self.MAX_ATTEMPTS:
            self.dead.append(delivery)
            return
        delivery.not_before = now + self.FIRST_DELAY * 2 ** (delivery.attempts - 1)
        heapq.heappush(self._queue, delivery)


def main() -> None:
    code = Kind("code", "Your code is {code}", priority=1, required=True)
    offer = Kind("offer", "{shop} has an offer for you")
    preferences = Preferences(default={"email"})
    preferences.choose("asha", offer, {"email", "push"})
    preferences.choose("ravi", offer, set())
    preferences.choose("ravi", code, set())
    service = NotificationService(
        [ConsoleChannel("email"), FlakyChannel("push", failures=2), FlakyChannel("sms", failures=99)], preferences
    )

    print("Demo 1: urgent messages first, preferences respected")
    service.notify(Notification("n1", "asha", offer, {"shop": "Books & Co"}), now=0)
    print(f"  offers for ravi: {service.notify(Notification('n2', 'ravi', offer, {'shop': 'x'}), now=0)}")
    service.notify(Notification("n3", "ravi", code, {"code": "4711"}), now=0)
    print(f"  the same id again: {service.notify(Notification('n1', 'asha', offer, {'shop': 'x'}), now=0)}")
    for second in range(4):
        print(f"  second {second}")
        service.run_due(now=second)

    print("\nDemo 2: a channel that never works ends in the dead-letter list")
    preferences.choose("mira", offer, {"sms"})
    service.notify(Notification("n4", "mira", offer, {"shop": "Books & Co"}), now=10)
    for second in range(10, 20):
        service.run_due(now=second)
    print(f"  dead: {[(d.channel.name, d.user, d.attempts) for d in service.dead]}")


if __name__ == "__main__":
    main()

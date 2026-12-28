"""Pub-Sub Engine in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

import heapq
import threading
import time
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class Message:
    position: int
    content: object


class Topic:
    """A log that only grows. `changed` wakes up readers."""

    def __init__(self) -> None:
        self._log: list[Message] = []
        self.changed = threading.Condition()

    def publish(self, content: object) -> int:
        with self.changed:
            message = Message(len(self._log), content)
            self._log.append(message)
            self.changed.notify_all()  # several subscriptions may be waiting
            return message.position

    # The caller of these must hold `changed`.
    def __len__(self) -> int:
        return len(self._log)

    def at(self, position: int) -> Message:
        return self._log[position]


class Subscription:
    """A position in a topic, plus messages that aren't acknowledged yet."""

    def __init__(self, topic: Topic, position: int, ack_timeout: float, clock: Callable[[], float]) -> None:
        self._topic = topic
        self._next = position
        self._ack_timeout = ack_timeout
        self._clock = clock
        self._deadlines: dict[int, float] = {}
        self._repeat: list[int] = []  # a heap: the oldest first

    def poll(self, timeout: float = 0) -> Message | None:
        """The next message, or None if there's nothing within the timeout."""
        with self._topic.changed:
            end = time.monotonic() + timeout
            while (position := self._take()) is None:
                left = end - time.monotonic()
                if left <= 0:
                    return None
                self._topic.changed.wait(left)
            self._deadlines[position] = self._clock() + self._ack_timeout
            return self._topic.at(position)

    def _take(self) -> int | None:
        now = self._clock()
        for position in [p for p, deadline in self._deadlines.items() if deadline <= now]:
            del self._deadlines[position]  # the worker was too slow or crashed
            heapq.heappush(self._repeat, position)
        if self._repeat:
            return heapq.heappop(self._repeat)
        if self._next < len(self._topic):
            self._next += 1
            return self._next - 1
        return None

    def ack(self, message: Message) -> bool:
        """False: too late, the message is being delivered again."""
        with self._topic.changed:
            return self._deadlines.pop(message.position, None) is not None

    def nack(self, message: Message) -> None:
        """It didn't work: deliver it again right away."""
        with self._topic.changed:
            if self._deadlines.pop(message.position, None) is not None:
                heapq.heappush(self._repeat, message.position)
                self._topic.changed.notify_all()

    @property
    def behind(self) -> int:
        with self._topic.changed:
            return len(self._topic) - self._next + len(self._deadlines) + len(self._repeat)


class Broker:
    def __init__(self, ack_timeout: float = 30, clock: Callable[[], float] = time.monotonic) -> None:
        self._ack_timeout = ack_timeout
        self._clock = clock
        self._topics: dict[str, Topic] = {}
        self._subscriptions: dict[tuple[str, str], Subscription] = {}
        self._lock = threading.Lock()

    def _topic(self, name: str) -> Topic:
        return self._topics.setdefault(name, Topic())

    def publish(self, topic: str, content: object) -> int:
        with self._lock:
            found = self._topic(topic)
        return found.publish(content)

    def subscribe(self, topic: str, name: str, from_start: bool = False) -> Subscription:
        """The same name gives the same subscription: workers share it."""
        with self._lock:
            if (topic, name) not in self._subscriptions:
                log = self._topic(topic)
                with log.changed:
                    position = 0 if from_start else len(log)
                self._subscriptions[(topic, name)] = Subscription(log, position, self._ack_timeout, self._clock)
            return self._subscriptions[(topic, name)]


def main() -> None:
    now = [0.0]
    broker = Broker(ack_timeout=10, clock=lambda: now[0])

    print("Demo 1: every subscription has its own position")
    emails = broker.subscribe("orders", "emails")
    for order in ("A1", "A2", "A3"):
        broker.publish("orders", order)
    history = broker.subscribe("orders", "history", from_start=True)
    late = broker.subscribe("orders", "late")
    first = emails.poll()
    print(f"  emails got {first.content}; behind: emails {emails.behind}, history {history.behind}, late {late.behind}")

    print("\nDemo 2: without an ack, the message comes back")
    second = emails.poll()
    emails.ack(first)
    now[0] = 11  # the worker with A2 has crashed
    again = emails.poll()
    print(f"  {second.content} was delivered again: {again == second}")
    print(f"  ack: {emails.ack(again)}, a second ack: {emails.ack(second)}")

    print("\nDemo 3: 3 workers share a subscription, another one gets everything")
    broker = Broker()
    shared, alone = broker.subscribe("numbers", "workers"), broker.subscribe("numbers", "audit")
    handled: list[tuple[int, object]] = []

    def work(worker: int) -> None:
        while (message := shared.poll(timeout=0.2)) is not None:
            handled.append((worker, message.content))
            time.sleep(0.0005)
            shared.ack(message)

    workers = [threading.Thread(target=work, args=(n,)) for n in range(3)]
    for worker in workers:
        worker.start()
    for number in range(90):
        broker.publish("numbers", number)
    for worker in workers:
        worker.join()
    audit = [alone.poll().content for _ in range(90)]
    print(f"  handled once each: {sorted(n for _, n in handled) == list(range(90))}")
    print(f"  workers involved: {len(Counter(w for w, _ in handled))}, audit in order: {audit == list(range(90))}")


if __name__ == "__main__":
    main()

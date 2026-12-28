"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

import random
import zlib
from collections import defaultdict, deque
from collections.abc import Callable
from dataclasses import dataclass, field


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. subscribe() replaces the list, so only the last subscriber is left.
#   2. publish() calls the subscribers' code: a slow one holds up the producer
#      and all the others.
#   3. An error in one action reaches the producer, and later subscribers get
#      nothing. The failed message is lost.
#   4. pop() takes the newest message, so the order is wrong.
#   5. Publishing to a topic without subscribers raises a KeyError.
#   6. All subscribers share one mutable message: a change by one is seen by
#      the others.
#   Fix: publish() only stores. Subscribers fetch when they're ready.
# ---------------------------------------------------------------------------
class Subscriber:
    MAX_ATTEMPTS = 3

    def __init__(self, action: Callable[[object], None]) -> None:
        self._action = action
        self._queue: deque[object] = deque()
        self.failed: list[object] = []

    def receive(self, message: object) -> None:
        self._queue.append(message)

    def work(self) -> None:
        """Runs in the subscriber's own thread, not in the producer's."""
        while self._queue:
            message = self._queue[0]
            for attempt in range(1, self.MAX_ATTEMPTS + 1):
                try:
                    self._action(message)
                    break
                except Exception:
                    if attempt == self.MAX_ATTEMPTS:
                        self.failed.append(message)
            self._queue.popleft()  # only after it has been handled


class Broker:
    def __init__(self) -> None:
        self._topics: defaultdict[str, list[Subscriber]] = defaultdict(list)

    def subscribe(self, topic: str, subscriber: Subscriber) -> None:
        self._topics[topic].append(subscriber)

    def publish(self, topic: str, message: object) -> None:
        """Use immutable messages, such as frozen dataclasses."""
        for subscriber in self._topics.get(topic, ()):
            subscriber.receive(message)


# ---------------------------------------------------------------------------
# Exercise 2: a trie of topic parts
# ---------------------------------------------------------------------------
Message = dict[str, object]


@dataclass(frozen=True)
class Subscription:
    name: str
    pattern: str
    condition: Callable[[Message], bool] = lambda message: True

    def __post_init__(self) -> None:
        parts = self.pattern.split(".")
        if "" in parts or "#" in parts[:-1]:
            raise ValueError(f"invalid pattern {self.pattern!r}")


class RouteNode:
    def __init__(self) -> None:
        self.children: dict[str, RouteNode] = {}
        self.here: list[Subscription] = []


class Router:
    def __init__(self) -> None:
        self._root = RouteNode()

    def add(self, subscription: Subscription) -> None:
        node = self._root
        for part in subscription.pattern.split("."):
            node = node.children.setdefault(part, RouteNode())
        node.here.append(subscription)

    def route(self, topic: str, message: Message) -> list[str]:
        found: list[Subscription] = []
        nodes = [self._root]
        for part in topic.split("."):
            self._collect_rest(nodes, found)
            nodes = [node.children[p] for node in nodes for p in (part, "*") if p in node.children]
        self._collect_rest(nodes, found)
        found += [subscription for node in nodes for subscription in node.here]
        return sorted({s.name for s in found if s.condition(message)})

    @staticmethod
    def _collect_rest(nodes: list[RouteNode], found: list[Subscription]) -> None:
        for node in nodes:  # '#' matches whatever follows, also nothing
            if "#" in node.children:
                found += node.children["#"].here


# ---------------------------------------------------------------------------
# Exercise 3: partitions and a consumer group
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Entry:
    partition: int
    position: int
    key: str
    content: object


class PartitionedTopic:
    def __init__(self, count: int) -> None:
        self.partitions: list[list[Entry]] = [[] for _ in range(count)]

    def publish(self, key: str, content: object) -> Entry:
        number = zlib.crc32(key.encode()) % len(self.partitions)
        entry = Entry(number, len(self.partitions[number]), key, content)
        self.partitions[number].append(entry)
        return entry


@dataclass
class ConsumerGroup:
    topic: PartitionedTopic
    _workers: list[str] = field(default_factory=list)
    _owner: dict[int, str] = field(default_factory=dict)
    _committed: defaultdict[int, int] = field(default_factory=lambda: defaultdict(int))
    _read: defaultdict[int, int] = field(default_factory=lambda: defaultdict(int))

    def join(self, worker: str) -> None:
        self._workers.append(worker)
        self._divide()

    def leave(self, worker: str) -> None:
        self._workers.remove(worker)
        self._divide()

    def _divide(self) -> None:
        previous, self._owner = self._owner, {}
        for number in range(len(self.topic.partitions)):
            if self._workers:
                self._owner[number] = self._workers[number % len(self._workers)]
            if self._owner.get(number) != previous.get(number):
                self._read[number] = self._committed[number]  # go back to what's certain

    def partitions(self, worker: str) -> list[int]:
        return [number for number, owner in self._owner.items() if owner == worker]

    def poll(self, worker: str) -> Entry | None:
        for number in self.partitions(worker):
            log = self.topic.partitions[number]
            if self._read[number] < len(log):
                self._read[number] += 1
                return log[self._read[number] - 1]
        return None

    def commit(self, worker: str, entry: Entry) -> bool:
        if self._owner.get(entry.partition) != worker:
            return False  # someone else has taken over this partition
        self._committed[entry.partition] = max(self._committed[entry.partition], entry.position + 1)
        return True


def main() -> None:
    print("Exercise 1: producers aren't affected by subscribers")
    seen: list[object] = []

    def picky(message: object) -> None:
        if message == "bad":
            raise ValueError(message)
        seen.append(message)

    broker, first, second = Broker(), Subscriber(picky), Subscriber(lambda message: None)
    broker.subscribe("news", first)
    broker.subscribe("news", second)
    broker.publish("nobody listens", "x")
    for message in ("one", "bad", "two"):
        broker.publish("news", message)
    first.work()
    assert seen == ["one", "two"] and first.failed == ["bad"]
    print(f"  handled {seen}, failed {first.failed}")

    print("\nExercise 2: routing")
    router = Router()
    for subscription in (
        Subscription("audit", "#"), Subscription("orders", "orders.#"), Subscription("paid", "orders.*.paid"),
        Subscription("billing", "orders.#", lambda m: m.get("amount", 0) > 0), Subscription("exact", "orders"),
    ):
        router.add(subscription)
    for topic, message in (
        ("orders", {}), ("orders.eu.paid", {"amount": 5}), ("orders.eu", {}), ("users.new", {}), ("ordersx", {}),
    ):
        print(f"  {topic:<15} {router.route(topic, message)}")
    try:
        Subscription("bad", "a.#.b")
    except ValueError as error:
        print(f"  {error}")

    print("\nExercise 3: partitions")
    topic, rng = PartitionedTopic(4), random.Random(8)
    counters: defaultdict[str, int] = defaultdict(int)
    for _ in range(300):
        key = rng.choice(["asha", "ravi", "mira", "dev", "zoe"])
        counters[key] += 1
        topic.publish(key, counters[key])
    group = ConsumerGroup(topic)
    group.join("w1")
    group.join("w2")
    assert group.partitions("w1") == [0, 2] and group.partitions("w2") == [1, 3]
    done: defaultdict[str, list[object]] = defaultdict(list)
    workers, idle, repeats = ["w1", "w2"], 0, 0
    while idle < 200:
        action = rng.random()
        if action < 0.02 and len(workers) < 4:
            workers.append(f"w{rng.randrange(10 ** 6)}")
            group.join(workers[-1])
        elif action < 0.04 and len(workers) > 1:
            group.leave(workers.pop(rng.randrange(len(workers))))
        worker = rng.choice(workers)
        entry = group.poll(worker)
        idle = idle + 1 if entry is None else 0
        if entry is None:
            continue
        if entry.content <= len(done[entry.key]):
            repeats += 1  # seen before: an idempotent worker ignores it
        else:
            done[entry.key].append(entry.content)
        if rng.random() < 0.9:  # sometimes a worker doesn't get to commit
            group.commit(worker, entry)
    assert all(done[key] == list(range(1, count + 1)) for key, count in counters.items())
    print(f"  300 messages in order for each key, {repeats} repeated deliveries ignored")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. How is it different from Observer?
   In Observer the subject calls its observers directly and waits for them.
   Here a broker stores messages in between. Producer and subscriber run
   independently, at different speeds, and don't know each other.

2. Why might a message arrive twice?
   A worker can finish its work and crash before acknowledging. The broker
   can't tell this from "never finished", and delivers again. Otherwise
   messages could be lost. So subscribers remember the ids they've handled.

3. Order with several workers?
   Partitions. All messages with the same key go to the same partition, and
   a partition is read by one worker at a time. The order holds per key, not
   for the whole topic, and that's usually what's needed.

4. The log keeps growing?
   Delete what every subscription has acknowledged, or keep messages for a
   fixed time or size. With fixed limits, a subscriber that's too far behind
   misses messages, so I'd watch how far behind each one is.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

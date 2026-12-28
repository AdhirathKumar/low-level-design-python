# Pub-Sub Engine — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Pub-Sub Engine in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a broker

*Tests: independence of the two sides.*

Find **at least 4** problems.

```python
class Broker:
    def __init__(self):
        self.topics = {}                     # name -> list of subscribers

    def subscribe(self, topic, subscriber):
        self.topics[topic] = [subscriber]

    def publish(self, topic, message):
        for s in self.topics[topic]:
            s.queue.append(message)
            s.handle()

class Subscriber:
    def __init__(self, action):
        self.queue = []
        self.action = action

    def handle(self):
        message = self.queue.pop()
        self.action(message)
```

> Hint: subscribe twice to one topic. Publish to a topic nobody has subscribed to. Let an action raise an error, or change the message (a dict). Give a subscriber two waiting messages.

---

## Exercise 2 — Refactor message routing

*Tests: patterns as objects.*

```python
def matches(pattern, topic):
    if pattern == topic:
        return True
    if pattern.endswith(".*"):
        return topic.startswith(pattern[:-1])
    return False

def route(subscriptions, topic, message):
    receivers = []
    for name, pattern in subscriptions:
        if matches(pattern, topic):
            if name == "billing" and message.get("amount", 0) == 0:
                continue
            if name == "eu-team" and message.get("region") != "eu":
                continue
            receivers.append(name)
    return receivers
```

Refactor so that:
1. Patterns work by parts: `*` stands for exactly one part, and `#` for zero or more parts at the end. So `orders.*.paid` matches `orders.eu.paid`, and `orders.#` matches `orders` and `orders.eu.paid`.
2. Conditions on the message belong to the subscription, not to `route`.
3. Invalid patterns, such as `a.#.b`, are refused when subscribing.
4. With many subscriptions, routing shouldn't check each of them: use a trie of parts.

---

## Exercise 3 — Build partitions

*Tests: order per key, with several workers.*

1. `PartitionedTopic(count)` with `publish(key, content)`. The same key always goes to the same partition. Use a hash that's the same after a restart; Python's `hash()` for text isn't.
2. `ConsumerGroup(topic)` has `join(worker)` and `leave(worker)`. The partitions are divided evenly, and each belongs to exactly one worker.
3. `poll(worker)` returns the next message from that worker's partitions, and `commit(message)` marks it as done.
4. When a worker leaves, others continue from the last *committed* position. Uncommitted messages are delivered again.
5. Show that for each key, messages are handled in order, even when workers join and leave.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. How is this different from the Observer pattern?
2. Why must subscribers be able to handle a message twice?
3. How do you keep messages in order with several workers?
4. The log keeps growing. What do you do?

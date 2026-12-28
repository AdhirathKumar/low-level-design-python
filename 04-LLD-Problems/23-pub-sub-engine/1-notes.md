# Pub-Sub Engine

**Phase 4 · Weeks 9–10 — Advanced Problems** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The problem

Design a message broker inside one process, similar to a small Kafka.

1. Producers publish messages to **topics**.
2. Subscribers receive the messages of their topics. Neither side knows the other.
3. A slow subscriber must not hold up producers or other subscribers.
4. Every subscriber reads at its own pace, and can start from the beginning.
5. Several workers can share the messages of one subscription.
6. A message counts as done only when it's been **acknowledged**. Otherwise it's delivered again.

**Out of scope:** network, disk, several machines.

> **Stop here and try it first.** Design and code it yourself in `practice/`, for 60 to 90 minutes. Then read on and compare. You'll learn far more from the differences than from reading the answer.

## Questions to ask first

- Does a new subscriber get old messages? *(It can choose.)*
- Is the order important? *(Yes, within a topic.)*
- May a message arrive twice? *(Yes: at least once. Losing messages is worse.)*

## Two designs

| | A queue per subscriber | One log, one position per subscriber |
|---|---|---|
| Publishing | Copy into every queue | Append once |
| Memory | Messages × subscribers | Messages |
| Read again from the start | Not possible | Set the position to 0 ✅ |
| Slow subscriber | Its queue grows | It's simply further behind |
| Known from | RabbitMQ | Kafka |

The second fits requirement 4, and it's simpler. **A topic is a list you only append to; a subscription is a number.**

```text
topic "orders":   [m0] [m1] [m2] [m3] [m4]
                         ^              ^
            emails: position 1     analytics: position 4
```

## Finding the classes

| Class | Responsibility |
|---|---|
| `Message` | Position, key, content. Immutable |
| `Topic` | The log; wakes up waiting readers |
| `Subscription` | A position, plus messages handed out but not yet acknowledged |
| `Broker` | The facade: topics and subscriptions by name |

## The key decisions

**Subscribers pull.** They ask for the next message when they're ready. If the broker pushed, a slow subscriber would be flooded.

**Taking isn't finishing.** `poll()` hands out a message and notes a deadline. `ack()` marks it as done. If the deadline passes without an `ack`, because the worker crashed, someone else gets the message.

**So messages may arrive twice.** A worker that finished but was too slow to acknowledge causes a repeat. Subscribers must be *idempotent*: remember the ids they've handled.

**Several workers, one subscription.** They share its position, so each message goes to one of them. Two *different* subscriptions each get everything.

**Check the core:** close this file and explain the difference between two workers and two subscriptions.

---

## Going deeper

### Order and several workers

With several workers, message 2 can be finished before message 1. If the order matters for each customer, split the topic into **partitions** by key: all messages of one customer land in the same partition, and each partition has one worker. Exercise 3.

### Memory

The log can't grow forever. Either delete what all subscriptions have acknowledged, or keep messages for a fixed time, as Kafka does. With the second, a subscriber that's very far behind loses messages and must be told.

### Follow-ups to expect

- **A message that always fails:** after N attempts, move it to a dead-letter topic.
- **Filters:** `orders.*`, or only messages with certain attributes.
- **Back-pressure:** a limit on the log; `publish` then waits, refuses or drops.
- **An async version:** `asyncio.Condition` in place of `threading.Condition`.

### Common mistakes

- Calling subscribers directly in `publish()`. That's Observer: one slow subscriber stops everything.
- Moving the position forward before the message has been handled.
- `notify()` instead of `notify_all()` when several subscriptions wait on one topic.

### As a FastAPI service

A WebSocket endpoint creates a subscription per connection and sends what it polls. With several server processes, use Redis or Kafka as the shared broker.

## Self-check

- [ ] Can I explain why one log is better than many queues here?
- [ ] Can I explain at-least-once, and what subscribers must do?
- [ ] Can I explain what partitions are for?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a broker
2. Refactor message routing
3. Build partitions
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

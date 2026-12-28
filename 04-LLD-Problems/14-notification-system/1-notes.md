# Notification System

**Phase 4 · Weeks 7–8 — Intermediate Problems** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The problem

Design the part of an app that sends notifications.

1. Channels: email, SMS and push. More will come.
2. Users choose which channels they want for each kind of message.
3. Messages are made from templates.
4. Sending happens in the background, so the caller doesn't wait.
5. A failed send is tried again. After several failures it's put aside.
6. The same notification isn't sent twice.

**Out of scope:** the providers themselves, a user interface, marketing campaigns.

> **Stop here and try it first.** Design and code it yourself in `practice/`, for 60 to 90 minutes. Then read on and compare. You'll learn far more from the differences than from reading the answer.

## Questions to ask first

- Are some messages more urgent? *(Yes: a one-time code goes before a newsletter.)*
- Can users switch off everything? *(Not security messages.)*
- What if one channel fails? *(It's retried alone. The others aren't affected.)*

## Finding the classes

| Class | Responsibility |
|---|---|
| `Notification` | Id, user, kind, data |
| `Channel` (interface) | Sends one text to one user |
| `Preferences` | Which channels does this user want for this kind? |
| `Templates` | Kind + data → text |
| `Delivery` | One notification on one channel, with its number of attempts |
| `NotificationService` | The facade: `notify()` and the workers |

## The key decisions

**One `Delivery` per channel.** A notification to email and push becomes two deliveries. If push fails, only push is retried. If you retried the whole notification, the user would get the email twice.

**A queue between asking and sending.** `notify()` creates the deliveries and returns. Workers take them from the queue. The caller isn't slowed down by a slow provider.

**Retries wait longer each time.** This is *exponential backoff*: 1 s, 2 s, 4 s… A provider that's in trouble isn't hit by a flood of retries. Retry only temporary errors; an invalid phone number won't become valid.

**After the last attempt: the dead-letter list.** The delivery is kept for someone to look at, not lost silently.

**No duplicates.** The caller gives each notification an id. If the service has seen it, nothing happens.

**Check the core:** close this file and explain why retries work per delivery and not per notification.

---

## Going deeper

### Patterns here

- **Strategy:** channels are interchangeable.
- **Observer:** the order service publishes "order shipped", and the notification service listens.
- **Decorator:** add rate limits or logging around a channel.
- **Factory:** create channels from configuration.

### Follow-ups to expect

- **Quiet hours:** a delivery isn't sent before a certain time. The same "not before" field serves retries.
- **Digest:** collect several messages and send one. Exercise 3.
- **Rate limit per user:** see the Rate Limiter topic.
- **Fallback:** if push fails for good, try SMS. That's a chain of channels.

### At-least-once

If the worker crashes after sending but before noting it, the message goes out again after the restart. Exactly-once delivery isn't possible with an outside provider. Send the delivery id along: many providers use it to ignore repeats.

### Common mistakes

- `time.sleep()` in the worker during a retry. It blocks all other deliveries; put it back with a later time instead.
- Preferences checked in every channel.
- A failure in one channel stopping the others.

### As a FastAPI service

`BackgroundTasks` is fine to begin with, but its tasks are lost on a restart. For real use, store deliveries in a database or a broker and run workers separately.

## Self-check

- [ ] Can I explain `Notification` vs `Delivery`?
- [ ] Can I explain backoff and the dead-letter list?
- [ ] Can I add WhatsApp without editing the service?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a notifier
2. Refactor message formatting
3. Build digests and quiet hours
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

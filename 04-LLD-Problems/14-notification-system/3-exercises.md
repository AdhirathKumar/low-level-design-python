# Notification System — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Notification System in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a notifier

*Tests: failures and duplicates.*

Every enabled channel should get the message exactly once, even if some calls fail. Find **at least 4** problems.

```python
import time

class Notifier:
    def __init__(self, channels, preferences):
        self.channels = channels            # {name: function(user, text)}
        self.preferences = preferences      # {user: [names]}
        self.sent_ids = []

    def notify(self, message_id, user, text):
        if message_id in self.sent_ids:
            return
        for attempt in range(3):
            try:
                for name in self.preferences[user]:
                    self.channels[name](user, text)
                self.sent_ids.append(message_id)
                return
            except Exception:
                time.sleep(0.01 * attempt)
```

> Hint: let the second of two channels fail once, and count the messages on the first. Then let it fail always. What does the caller learn? What about a user without preferences?

---

## Exercise 2 — Refactor message formatting

*Tests: separating content from channels.*

```python
def build(kind, channel, data):
    if kind == "shipped":
        if channel == "email":
            return f"Subject: On its way\n\nHi {data['name']}, order {data['order']} has shipped."
        elif channel == "sms":
            return f"Order {data['order']} shipped"
        elif channel == "push":
            return f"{data['order']} shipped"
    elif kind == "otp":
        if channel == "email":
            return f"Subject: Your code\n\nHi {data['name']}, your code is {data['code']}."
        elif channel == "sms":
            return f"Code: {data['code']}"
```

Refactor so that:
1. Templates are data, stored per kind and channel, with a default text per kind for channels without their own.
2. Missing data is reported with all the missing field names, *before* anything is sent.
3. Each channel has its own limits: SMS cuts at 30 characters and adds `...`.
4. Adding a Hindi version means adding data, not code. If a language is missing, English is used.

---

## Exercise 3 — Build digests and quiet hours

*Tests: time-based rules without sleeping.*

1. `Digest(window)` collects messages per user. The first message starts the window. `due(now)` returns one combined message per user whose window has ended: `"3 updates: a, b, c"`, or simply the text if there's only one.
2. Urgent messages skip the digest and are returned immediately by `add`.
3. `QuietHours(start, end)` moves a time inside quiet hours to their end. It must handle 22 to 7, across midnight. Times are hours, counted from 0 and going past 24.
4. Combine them: a digest that would be due in quiet hours waits until they end. Urgent messages ignore quiet hours.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. What happens when the push provider is down for a minute?
2. Which errors should be retried?
3. Can you guarantee that a user gets each message exactly once?
4. How would you add WhatsApp?

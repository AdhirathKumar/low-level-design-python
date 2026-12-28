# Rate Limiter — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Rate Limiter in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in two limiters

*Tests: time and counting.*

Find **at least 4** problems across the two classes.

```python
import time

class SlidingWindow:
    def __init__(self, limit, window):
        self.limit, self.window = limit, window
        self.requests = []

    def allow(self, client):
        now = time.time()
        self.requests.append(now)
        self.requests = [t for t in self.requests if t > now - self.window]
        return len(self.requests) <= self.limit

class TokenBucket:
    def __init__(self, capacity, per_second):
        self.capacity, self.rate = capacity, per_second
        self.tokens = capacity
        self.updated = time.time()

    def allow(self):
        now = time.time()
        self.tokens += int((now - self.updated) * self.rate)
        self.updated = now
        if self.tokens > 0:
            self.tokens -= 1
            return True
        return False
```

> Hint: use two clients. Keep calling while you're refused: do you ever get back in? Call the bucket ten times a second at a rate of 1 per second. Wait an hour, and then send a burst.

---

## Exercise 2 — Refactor limits out of the endpoints

*Tests: configuration as data, and a decorator.*

```python
counts = {}

def login(user, now):
    key = ("login", user, now // 60)
    counts[key] = counts.get(key, 0) + 1
    if counts[key] > 5:
        return 429, "too many logins"
    return 200, "welcome"

def search(user, plan, now):
    limit = 100 if plan == "pro" else 10
    key = ("search", user, now // 60)
    counts[key] = counts.get(key, 0) + 1
    if counts[key] > limit:
        return 429, "too many searches"
    return 200, "results"
```

Refactor so that:
1. The endpoints contain no counting. A decorator `@limited("search")` does it.
2. Limits are data: per endpoint and plan, with a default plan.
3. A refusal is `429` with the seconds until the next try.
4. Old windows don't stay in memory.
5. An endpoint without a configured limit fails when the app starts, not at the first request.

---

## Exercise 3 — Build several limits at once

*Tests: all or nothing.*

1. `MultiLimiter([(limit, window), ...])` applies several sliding windows to the same client, such as 3 per second and 5 per minute.
2. A request goes through only if **all** agree. A refused request must not count in any of them.
3. A refusal says which limit was hit, and when the request could succeed: the longest waiting time of all the limits that are full.
4. `allow(client, now, cost=1)` supports requests that count for more. A cost above a limit can never succeed and is an error.
5. It's safe with threads.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. Compare fixed window and token bucket.
2. How does a token bucket refill without a background thread?
3. Your API runs on ten servers. How do you limit a user overall?
4. Redis is down. Do you let requests through?

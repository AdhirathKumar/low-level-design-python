# Rate Limiter

**Phase 4 · Weeks 9–10 — Advanced Problems** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The problem

Design a component that limits how often a client may call an API.

1. `allow(client)` returns whether this request may go through.
2. The limit is configurable, such as 100 requests per minute.
3. Different clients don't affect each other.
4. It supports several algorithms.
5. A refused client learns when to try again.
6. It's safe with threads, and memory doesn't grow forever.

**Out of scope:** the network layer, user accounts.

> **Stop here and try it first.** Design and code it yourself in `practice/`, for 60 to 90 minutes. Then read on and compare. You'll learn far more from the differences than from reading the answer.

## Questions to ask first

- Are short bursts all right? *(That decides the algorithm.)*
- One server or many? *(One first. Then we talk about many.)*
- Limit per user, per IP address or per endpoint? *(The caller passes a key, so any of them.)*

## The four algorithms

| Algorithm | Idea | Bursts | Memory per client |
|---|---|---|---|
| **Fixed window** | Count per calendar minute | Up to 2× at the border | 2 numbers |
| **Sliding log** | Remember the time of each request | Exact | One entry per request |
| **Sliding counter** | Mix this window's count with the last one | Nearly exact | 3 numbers |
| **Token bucket** | Tokens refill steadily; each request takes one | Allowed, up to the bucket's size | 2 numbers |

**The weakness of the fixed window:** with 100 per minute, a client can send 100 at 0:59 and 100 at 1:01. That's 200 in two seconds.

**Token bucket** is the usual choice: it allows short bursts and limits the average.

## The key decisions

**The token bucket needs no timer.** Don't add tokens in the background. Calculate how many have arrived since the last request:

```python
def allow(self, now: float) -> bool:
    elapsed = now - self._updated
    self._tokens = min(self._capacity, self._tokens + elapsed * self._rate)
    self._updated = now
    if self._tokens < 1:
        return False
    self._tokens -= 1
    return True
```

**Algorithm behind an interface, one object per client.** `RateLimiter` holds a dict from key to algorithm object. The algorithms know nothing about clients.

**Return a decision, not only a `bool`:** allowed, remaining, and `retry_after`. The API needs them for its headers.

**The clock is passed in,** and it's `time.monotonic`: the normal clock can jump.

**Check the core:** close this file and write the token bucket.

---

## Going deeper

### Memory

A dict entry per client that never goes away is a memory leak, and attackers can use it by inventing keys. Remove clients that have been inactive for a while; an unused bucket is full again anyway, so nothing is lost.

### Many servers

Each server with its own counter allows N times the limit. Move the state to Redis. Reading, calculating and writing must be **one** atomic step: use a Lua script, or `INCR` with an expiry time for fixed windows. Also decide what happens if Redis is down: let everything through (*fail open*) or refuse (*fail closed*).

### Follow-ups to expect

- **Several limits at once:** 10 per second *and* 1000 per hour. All must agree, and a refused request must not use up the others. Exercise 3.
- **Expensive requests:** `allow(key, cost=5)`.
- **Different limits per plan:** look up the configuration by client.

### Common mistakes

- `time.time()`, which jumps when the clock is corrected.
- Check and update as two steps without a lock.
- One lock for all clients during slow work. The calculation here is so short that it's fine.

### As a FastAPI service

A dependency such as `Depends(limit(100, per=60))`, or middleware. Refuse with **429 Too Many Requests** and a `Retry-After` header.

## Self-check

- [ ] Can I name four algorithms with a strength and weakness each?
- [ ] Can I write a token bucket without a timer?
- [ ] Can I explain what changes with several servers?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in two limiters
2. Refactor limits out of the endpoints
3. Build several limits at once
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

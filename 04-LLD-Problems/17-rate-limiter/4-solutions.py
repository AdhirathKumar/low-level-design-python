"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

import functools
import math
import threading
from collections import defaultdict, deque
from collections.abc import Callable
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   SlidingWindow
#   1. All clients share one list; `client` is ignored.
#   2. Refused requests are recorded too. A client that keeps trying is never
#      let in again.
#   TokenBucket
#   3. int() throws away fractions, and `updated` is moved anyway. With
#      frequent calls the bucket never refills.
#   4. The number of tokens has no upper limit, so an hour of silence allows
#      a huge burst.
#   Both
#   5. time.time() can jump. Use time.monotonic(), or pass the time in.
#   6. No lock.
# ---------------------------------------------------------------------------
class SlidingWindow:
    def __init__(self, limit: int, window: float) -> None:
        self._limit, self._window = limit, window
        self._requests: defaultdict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def allow(self, client: str, now: float) -> bool:
        with self._lock:
            times = self._requests[client]
            while times and times[0] <= now - self._window:
                times.popleft()
            if len(times) >= self._limit:
                return False
            times.append(now)
            return True


class TokenBucket:
    def __init__(self, capacity: int, per_second: float, now: float) -> None:
        self._capacity, self._rate = capacity, per_second
        self._tokens, self._updated = float(capacity), now
        self._lock = threading.Lock()

    def allow(self, now: float) -> bool:
        with self._lock:
            self._tokens = min(self._capacity, self._tokens + (now - self._updated) * self._rate)
            self._updated = now
            if self._tokens < 1:
                return False
            self._tokens -= 1
            return True


# ---------------------------------------------------------------------------
# Exercise 2: limits as data, applied by a decorator
# ---------------------------------------------------------------------------
WINDOW = 60
LIMITS = {
    "login": {"default": 5},
    "search": {"default": 10, "pro": 100},
}
Response = tuple[int, str]


class WindowCounter:
    """Counts per key in the current window and forgets the earlier ones."""

    def __init__(self) -> None:
        self._window = -1
        self._counts: defaultdict[tuple[str, str], int] = defaultdict(int)
        self._lock = threading.Lock()

    def allow(self, key: tuple[str, str], limit: int, now: float) -> bool:
        with self._lock:
            window = math.floor(now / WINDOW)
            if window != self._window:
                self._window = window
                self._counts.clear()
            if self._counts[key] >= limit:
                return False
            self._counts[key] += 1
            return True


counter = WindowCounter()


def limited(name: str) -> Callable:
    limits = LIMITS[name]  # runs when the module is loaded: fails early

    def decorator(endpoint: Callable[..., Response]) -> Callable[..., Response]:
        @functools.wraps(endpoint)
        def wrapper(user: str, now: float, plan: str = "default") -> Response:
            limit = limits.get(plan, limits["default"])
            if not counter.allow((name, user), limit, now):
                return 429, f"retry after {math.ceil(WINDOW - now % WINDOW)} s"
            return endpoint(user)
        return wrapper
    return decorator


@limited("login")
def login(user: str) -> Response:
    return 200, "welcome"


@limited("search")
def search(user: str) -> Response:
    return 200, "results"


# ---------------------------------------------------------------------------
# Exercise 3: several windows, checked together before anything is recorded
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Refusal:
    limit: int
    window: float
    retry_after: float


class MultiLimiter:
    def __init__(self, limits: list[tuple[int, float]]) -> None:
        self._limits = limits
        self._longest = max(window for _, window in limits)
        self._log: defaultdict[str, deque[tuple[float, int]]] = defaultdict(deque)
        self._lock = threading.Lock()

    def allow(self, client: str, now: float, cost: int = 1) -> Refusal | None:
        """None means: go ahead."""
        for limit, _ in self._limits:
            if cost > limit:
                raise ValueError(f"a cost of {cost} can never fit into a limit of {limit}")
        with self._lock:
            log = self._log[client]  # (time, cost), shared by all windows
            while log and log[0][0] <= now - self._longest:
                log.popleft()
            refusals = [
                Refusal(limit, window, wait)
                for limit, window in self._limits
                if (wait := self._wait(log, limit, window, now, cost)) > 0
            ]
            if refusals:
                return max(refusals, key=lambda refusal: refusal.retry_after)
            log.append((now, cost))
            return None

    @staticmethod
    def _wait(log: deque[tuple[float, int]], limit: int, window: float, now: float, cost: int) -> float:
        inside = [(time, c) for time, c in log if time > now - window]
        too_much = sum(c for _, c in inside) + cost - limit
        wait = 0.0
        for time, c in inside:  # the oldest leave the window first
            if too_much <= 0:
                break
            too_much -= c
            wait = time + window - now
        return wait


def main() -> None:
    print("Exercise 1: fair to clients, and refills correctly")
    window = SlidingWindow(2, 10)
    assert [window.allow("a", t) for t in (0, 1, 2, 9)] == [True, True, False, False]
    assert window.allow("b", 2) and window.allow("a", 10)
    bucket = TokenBucket(2, per_second=1, now=0)
    allowed = [bucket.allow(tenth / 10) for tenth in range(50)]
    assert sum(allowed) in (6, 7) and [bucket.allow(3600) for _ in range(3)] == [True, True, False]
    print(f"  {sum(allowed)} of 50 requests in 5 s with 2 tokens + 1 per second")

    print("\nExercise 2: limits as data")
    assert [login("asha", now=1)[0] for _ in range(6)] == [200] * 5 + [429]
    print(f"  6th login: {login('asha', now=45.5)}, next minute: {login('asha', now=60)}")
    assert [search("ravi", now=61, plan="pro")[0] for _ in range(20)] == [200] * 20
    assert search("mira", now=61, plan="unknown")[0] == 200
    try:
        limited("checkout")
    except KeyError as error:
        print(f"  no limit configured: KeyError {error}")

    print("\nExercise 3: several limits")
    limiter = MultiLimiter([(3, 1), (5, 60)])
    assert [limiter.allow("a", 0) for _ in range(3)] == [None] * 3
    refusal = limiter.allow("a", 0.25)
    assert refusal == Refusal(3, 1, 0.75)
    assert limiter.allow("a", 1) is None and limiter.allow("a", 1.5) is None  # refusals didn't count
    print(f"  4th in a second: {refusal}\n  6th in a minute: {limiter.allow('a', 2)}")
    assert limiter.allow("b", 0, cost=3) is None and limiter.allow("b", 1, cost=3) == Refusal(5, 60, 59)
    try:
        limiter.allow("b", 1, cost=4)
    except ValueError as error:
        print(f"  {error}")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. Fixed window vs token bucket?
   A fixed window counts per time slot. It's the simplest, but allows twice
   the limit around the border between two slots. A token bucket allows
   bursts up to its size and limits the average rate exactly. Both need only
   two numbers per client.

2. Refill without a thread?
   It stores the time of the last update. On each request it works out how
   many tokens have arrived since then, adds them up to the capacity, and
   then takes one.

3. Ten servers?
   The counters move to a shared store such as Redis. Reading, calculating
   and writing must be atomic, so I'd use a Lua script. Checking a local
   limit first saves calls when a client is far over the limit.

4. Redis is down?
   It depends on what the limit protects. For fair use I'd let requests
   through, since the API shouldn't fail because of its limiter. For logins
   or anything expensive, I'd fall back to a strict limit per server.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

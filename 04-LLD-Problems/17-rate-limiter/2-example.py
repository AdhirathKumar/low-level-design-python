"""Rate Limiter in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

import math
import threading
import time
from abc import ABC, abstractmethod
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class Decision:
    allowed: bool
    retry_after: float = 0.0


class Algorithm(ABC):
    """The state of one client. RateLimiter does the locking."""

    @abstractmethod
    def request(self, now: float) -> Decision: ...


class FixedWindow(Algorithm):
    def __init__(self, limit: int, window: float) -> None:
        self._limit, self._window = limit, window
        self._current, self._count = -1, 0

    def request(self, now: float) -> Decision:
        number = math.floor(now / self._window)
        if number != self._current:
            self._current, self._count = number, 0
        if self._count >= self._limit:
            return Decision(False, (number + 1) * self._window - now)
        self._count += 1
        return Decision(True)


class SlidingLog(Algorithm):
    def __init__(self, limit: int, window: float) -> None:
        self._limit, self._window = limit, window
        self._times: deque[float] = deque()

    def request(self, now: float) -> Decision:
        while self._times and self._times[0] <= now - self._window:
            self._times.popleft()
        if len(self._times) >= self._limit:
            return Decision(False, self._times[0] + self._window - now)
        self._times.append(now)
        return Decision(True)


class SlidingCounter(Algorithm):
    """Estimates the last window from two counters."""

    def __init__(self, limit: int, window: float) -> None:
        self._limit, self._window = limit, window
        self._current, self._count, self._previous = -1, 0, 0

    def request(self, now: float) -> Decision:
        number = math.floor(now / self._window)
        if number != self._current:
            self._previous = self._count if number == self._current + 1 else 0
            self._current, self._count = number, 0
        share_of_previous = 1 - (now / self._window - number)
        if self._previous * share_of_previous + self._count + 1 > self._limit:
            return Decision(False, (number + 1) * self._window - now)  # an upper bound
        self._count += 1
        return Decision(True)


class TokenBucket(Algorithm):
    def __init__(self, capacity: int, per_second: float) -> None:
        self._capacity, self._rate = capacity, per_second
        self._tokens = float(capacity)
        self._updated: float | None = None

    def request(self, now: float) -> Decision:
        if self._updated is not None:  # what has flowed in since last time?
            self._tokens = min(self._capacity, self._tokens + (now - self._updated) * self._rate)
        self._updated = now
        if self._tokens < 1:
            return Decision(False, (1 - self._tokens) / self._rate)
        self._tokens -= 1
        return Decision(True)


class RateLimiter:
    def __init__(
        self, create: Callable[[], Algorithm], idle_after: float, clock: Callable[[], float] = time.monotonic
    ) -> None:
        self._create = create
        self._idle_after = idle_after
        self._clock = clock
        self._clients: dict[str, tuple[Algorithm, float]] = {}  # with the last use
        self._next_cleanup = clock() + idle_after
        self._lock = threading.Lock()

    def allow(self, client: str) -> Decision:
        with self._lock:
            now = self._clock()
            if now >= self._next_cleanup:
                self._forget_idle(now)
            algorithm, _ = self._clients.get(client) or (self._create(), now)
            self._clients[client] = (algorithm, now)
            return algorithm.request(now)

    def _forget_idle(self, now: float) -> None:
        self._clients = {c: (a, used) for c, (a, used) in self._clients.items() if now - used < self._idle_after}
        self._next_cleanup = now + self._idle_after

    def __len__(self) -> int:
        return len(self._clients)


def main() -> None:
    print("Demo 1: limit 10 per 60 s. 10 requests at 0:59, 10 more at 1:01")
    for create in (
        lambda: FixedWindow(10, 60), lambda: SlidingLog(10, 60),
        lambda: SlidingCounter(10, 60), lambda: TokenBucket(10, per_second=10 / 60),
    ):
        algorithm = create()
        allowed = sum(algorithm.request(now).allowed for now in [59.0] * 10 + [61.0] * 10)
        print(f"  {type(algorithm).__name__:<15} allows {allowed} of 20 in two seconds")

    print("\nDemo 2: a token bucket of 3, refilled with 1 per second")
    bucket = TokenBucket(3, per_second=1)
    print(f"  burst of 5: {[bucket.request(0.0).allowed for _ in range(5)]}")
    print(f"  retry after {bucket.request(0.5).retry_after} s; two seconds later: {bucket.request(2.5).allowed}")

    print("\nDemo 3: clients are separate, 50 threads, and idle clients are forgotten")
    now = [0.0]
    limiter = RateLimiter(lambda: TokenBucket(5, per_second=1), idle_after=60, clock=lambda: now[0])
    results: list[bool] = []
    threads = [threading.Thread(target=lambda: results.append(limiter.allow("asha").allowed)) for _ in range(50)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    print(f"  asha: {sum(results)} of 50 allowed; ravi: {limiter.allow('ravi').allowed}")
    now[0] = 100
    limiter.allow("mira")
    print(f"  clients in memory after 100 s: {len(limiter)}")


if __name__ == "__main__":
    main()

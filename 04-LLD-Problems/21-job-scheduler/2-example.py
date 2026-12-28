"""Job Scheduler in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

import heapq
import itertools
import threading
import time
from abc import ABC, abstractmethod
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor


class Schedule(ABC):
    @abstractmethod
    def next_run(self, planned: float, now: float) -> float | None:
        """When to run again after a run planned for `planned`. None: never."""


class Once(Schedule):
    def next_run(self, planned: float, now: float) -> float | None:
        return None


class Every(Schedule):
    """Fixed rate. Runs that were missed are skipped, not made up."""

    def __init__(self, seconds: float) -> None:
        self._seconds = seconds

    def next_run(self, planned: float, now: float) -> float | None:
        missed = max(0, int((now - planned) // self._seconds))
        return planned + (missed + 1) * self._seconds


class Job:
    def __init__(self, name: str, action: Callable[[], None], schedule: Schedule, max_retries: int) -> None:
        self.name = name
        self.action = action
        self.schedule = schedule
        self.max_retries = max_retries
        self.failures = 0
        self.cancelled = False

    def cancel(self) -> None:
        self.cancelled = True  # skipped when its turn comes


class Scheduler:
    RETRY_DELAY = 0.01

    def __init__(self, workers: int, clock: Callable[[], float] = time.monotonic) -> None:
        self._clock = clock
        self._heap: list[tuple[float, int, Job]] = []
        self._order = itertools.count()  # so equal times never compare jobs
        self._changed = threading.Condition()
        self._stopping = False
        self._pool = ThreadPoolExecutor(workers)
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def add(
        self, name: str, action: Callable[[], None], delay: float = 0,
        schedule: Schedule | None = None, max_retries: int = 0,
    ) -> Job:
        job = Job(name, action, schedule or Once(), max_retries)
        self._push(job, self._clock() + delay)
        return job

    def _push(self, job: Job, when: float) -> None:
        with self._changed:
            if not self._stopping:
                heapq.heappush(self._heap, (when, next(self._order), job))
                self._changed.notify()  # this may be earlier than the current wait

    def _loop(self) -> None:
        with self._changed:
            while not self._stopping:
                if not self._heap:
                    self._changed.wait()
                    continue
                planned, _, job = self._heap[0]
                wait = planned - self._clock()
                if wait > 0:
                    self._changed.wait(wait)
                    continue
                heapq.heappop(self._heap)
                if not job.cancelled:
                    self._pool.submit(self._run, job, planned)  # never run it here

    def _run(self, job: Job, planned: float) -> None:
        try:
            job.action()
        except Exception as error:  # a failing job must not stop the others
            job.failures += 1
            if job.failures <= job.max_retries:
                self._push(job, self._clock() + self.RETRY_DELAY * 2 ** (job.failures - 1))
                return
            print(f"  [{job.name} gave up: {error}]")
        job.failures = 0
        following = job.schedule.next_run(planned, self._clock())
        if following is not None:  # only now, so it can't overlap with itself
            self._push(job, following)

    def shutdown(self) -> None:
        """No new runs. Waits for the jobs that are running."""
        with self._changed:
            self._stopping = True
            self._changed.notify()
        self._thread.join()
        self._pool.shutdown(wait=True)


def main() -> None:
    log: list[str] = []
    scheduler = Scheduler(workers=2)

    print("Demo 1: by time, not by the order of adding")
    scheduler.add("later", lambda: log.append("later"), delay=0.06)
    scheduler.add("sooner", lambda: log.append("sooner"), delay=0.02)
    cancelled = scheduler.add("cancelled", lambda: log.append("cancelled"), delay=0.04)
    cancelled.cancel()
    time.sleep(0.12)
    print(f"  {log}")

    print("\nDemo 2: a job that fails twice, and one that never works")
    attempts = itertools.count(1)

    def flaky() -> None:
        if next(attempts) < 3:
            raise ConnectionError("not yet")
        log.append("flaky worked")

    def broken() -> None:
        raise ValueError("bad input")

    scheduler.add("flaky", flaky, max_retries=3)
    scheduler.add("broken", broken, max_retries=1)
    time.sleep(0.15)
    print(f"  {log[-1]}")

    print("\nDemo 3: a repeating job, then a clean shutdown")
    ticks: list[float] = []
    scheduler.add("tick", lambda: ticks.append(time.monotonic()), schedule=Every(0.03))
    time.sleep(0.2)
    scheduler.shutdown()
    count = len(ticks)
    time.sleep(0.06)
    print(f"  ran several times: {count >= 3}, stopped after shutdown: {len(ticks) == count}")

    print("\nDemo 4: missed runs are skipped (planned 0, every 10, woke up at 35)")
    print(f"  next run: {Every(10).next_run(planned=0, now=35)}")


if __name__ == "__main__":
    main()

"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

import heapq
import itertools
import threading
import time
from abc import ABC, abstractmethod
from collections.abc import Callable, Iterable
from concurrent.futures import FIRST_COMPLETED, Future, ThreadPoolExecutor, wait

# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. sort() compares functions when two jobs have the same time and
#      interval, which raises a TypeError.
#   2. Removing from the list while looping skips the next job. cancel() has
#      the same problem.
#   3. An error in one job stops all the jobs after it. A one-time job that
#      fails stays in the list and runs again every time.
#   4. now + interval drifts: every small delay is added to all later runs.
#   5. After changing job[0] the list isn't sorted any more, and every call
#      looks at all the jobs.
#   6. Cancelling by function hits every job that uses the same function.
# ---------------------------------------------------------------------------
class Job:
    def __init__(self, function: Callable[[], None], interval: float | None) -> None:
        self.function = function
        self.interval = interval
        self.cancelled = False


class Scheduler:
    def __init__(self) -> None:
        self._heap: list[tuple[float, int, Job]] = []
        self._order = itertools.count()
        self.errors: list[Exception] = []

    def add(self, function: Callable[[], None], when: float, interval: float | None = None) -> Job:
        job = Job(function, interval)
        heapq.heappush(self._heap, (when, next(self._order), job))
        return job

    def run_due(self, now: float) -> None:
        while self._heap and self._heap[0][0] <= now:
            when, _, job = heapq.heappop(self._heap)
            if job.cancelled:
                continue
            try:
                job.function()
            except Exception as error:
                self.errors.append(error)
            if job.interval is not None:
                following = when + job.interval
                while following <= now:  # skip runs that were missed
                    following += job.interval
                heapq.heappush(self._heap, (following, next(self._order), job))


# ---------------------------------------------------------------------------
# Exercise 2: schedules that can be combined
# ---------------------------------------------------------------------------
DAY = 86_400


class Schedule(ABC):
    @abstractmethod
    def after(self, now: float) -> float | None:
        """The first run later than now, or None."""


class Once(Schedule):
    def __init__(self, at: float) -> None:
        self._at = at

    def after(self, now: float) -> float | None:
        return self._at if self._at > now else None


class Every(Schedule):
    def __init__(self, seconds: float, start: float = 0) -> None:
        self._seconds, self._start = seconds, start

    def after(self, now: float) -> float | None:
        if now < self._start:
            return self._start
        steps = (now - self._start) // self._seconds + 1
        return self._start + steps * self._seconds


class Daily(Every):
    def __init__(self, hour: int) -> None:
        super().__init__(DAY, start=hour * 3600)


class Until(Schedule):
    def __init__(self, inner: Schedule, end: float) -> None:
        self._inner, self._end = inner, end

    def after(self, now: float) -> float | None:
        run = self._inner.after(now)
        return run if run is not None and run <= self._end else None


class Skip(Schedule):
    def __init__(self, inner: Schedule, days: set[int]) -> None:
        if len(days) >= 7:
            raise ValueError("at least one weekday must be left")
        self._inner, self._days = inner, days

    def after(self, now: float) -> float | None:
        run = self._inner.after(now)
        while run is not None and run // DAY % 7 in self._days:
            run = self._inner.after(run)
        return run


class Either(Schedule):
    def __init__(self, *schedules: Schedule) -> None:
        self._schedules = schedules

    def after(self, now: float) -> float | None:
        return min((run for s in self._schedules if (run := s.after(now)) is not None), default=None)


def upcoming(schedule: Schedule, now: float, count: int) -> list[float]:
    runs: list[float] = []
    while len(runs) < count and (run := schedule.after(now)) is not None:
        runs.append(run)
        now = run
    return runs


# ---------------------------------------------------------------------------
# Exercise 3: workflow
# ---------------------------------------------------------------------------
class InvalidWorkflow(Exception):
    pass


class Workflow:
    def __init__(self) -> None:
        self._actions: dict[str, Callable[[], None]] = {}
        self._after: dict[str, tuple[str, ...]] = {}

    def add(self, name: str, action: Callable[[], None], after: Iterable[str] = ()) -> None:
        if name in self._actions:
            raise InvalidWorkflow(f"{name} was added twice")
        self._actions[name] = action
        self._after[name] = tuple(after)

    def _check(self) -> None:
        for name, needed in self._after.items():
            for other in needed:
                if other not in self._actions:
                    raise InvalidWorkflow(f"{name} needs {other}, which doesn't exist")
        finished: set[str] = set()

        def visit(name: str, path: list[str]) -> None:
            if name in path:
                raise InvalidWorkflow(" -> ".join([*path[path.index(name):], name]))
            if name not in finished:
                for other in self._after[name]:
                    visit(other, [*path, name])
                finished.add(name)

        for name in self._actions:
            visit(name, [])

    def run(self, workers: int) -> dict[str, str]:
        self._check()
        status: dict[str, str] = {}
        running: dict[Future, str] = {}
        with ThreadPoolExecutor(workers) as pool:
            while len(status) < len(self._actions):
                self._start_ready(pool, status, running)
                if not running:
                    continue  # some jobs were just skipped, look again
                done, _ = wait(running, return_when=FIRST_COMPLETED)
                for future in done:
                    status[running.pop(future)] = "failed" if future.exception() else "done"
        return status

    def _start_ready(self, pool: ThreadPoolExecutor, status: dict[str, str], running: dict[Future, str]) -> None:
        for name in self._actions:
            if name in status or name in running.values():
                continue
            results = [status.get(other) for other in self._after[name]]
            if "failed" in results or "skipped" in results:
                status[name] = "skipped"
            elif all(result == "done" for result in results):
                running[pool.submit(self._actions[name])] = name


def main() -> None:
    print("Exercise 1: errors, equal times and no drift")
    scheduler, log = Scheduler(), []

    def broken() -> None:
        raise ValueError("oops")

    scheduler.add(broken, when=1)
    scheduler.add(lambda: log.append("a"), when=1)
    scheduler.add(lambda: log.append("b"), when=1)
    scheduler.add(lambda: log.append("never"), when=1).cancelled = True
    scheduler.run_due(now=1)
    assert log == ["a", "b"] and len(scheduler.errors) == 1
    times: list[float] = []
    clock = [0.0]
    scheduler.add(lambda: times.append(clock[0]), when=10, interval=10)
    for clock[0] in (10.4, 19.9, 20.4, 30.4, 65, 69, 70):
        scheduler.run_due(clock[0])
    assert times == [10.4, 20.4, 30.4, 65, 70]
    print(f"  ran at {times}")

    print("\nExercise 2: schedules")
    assert upcoming(Every(10), now=3, count=3) == [10, 20, 30] and upcoming(Once(5), 5, 3) == []
    workdays = Skip(Daily(hour=9), days={5, 6})
    friday_noon = 4 * DAY + 12 * 3600
    print(f"  after Friday noon: day {workdays.after(friday_noon) // DAY:.0f}, a Monday")
    assert workdays.after(friday_noon) == 7 * DAY + 9 * 3600
    combined = Until(Either(Every(10), Every(15)), end=45)
    assert upcoming(combined, now=0, count=99) == [10, 15, 20, 30, 40, 45]
    print(f"  every 10 or 15, until 45: {upcoming(combined, 0, 99)}")

    print("\nExercise 3: workflow")
    order: list[str] = []
    together = threading.Barrier(2, timeout=5)  # both must be running at once

    def step(name: str) -> Callable[[], None]:
        return lambda: order.append(name)

    def meet() -> None:
        together.wait()
        order.append("load")

    workflow = Workflow()
    workflow.add("report", step("report"), after=["load a", "load b"])
    workflow.add("load a", meet)
    workflow.add("load b", meet)
    workflow.add("broken", broken)
    workflow.add("needs broken", step("x"), after=["broken"])
    workflow.add("needs that", step("y"), after=["needs broken", "load a"])
    result = workflow.run(workers=3)
    assert order == ["load", "load", "report"]
    print(f"  {dict(sorted(result.items()))}")
    circle = Workflow()
    for name, after in (("a", ["b"]), ("b", ["c"]), ("c", ["b"])):
        circle.add(name, time.sleep, after)
    try:
        circle.run(workers=1)
    except InvalidWorkflow as error:
        print(f"  refused: {error}")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. How long does it wait?
   The heap's top is the next job. It waits for the difference between that
   time and now, on a condition variable. If someone adds an earlier job, the
   condition is notified and it calculates again.

2. The job takes longer than its interval?
   It isn't put back into the heap until it has finished, so it can't overlap
   with itself. Runs missed in the meantime are skipped, and the next one is
   at the next planned time.

3. Testing without waiting?
   I separate the logic from the clock and the threads. A function answers
   "what's due at time t?", and tests call it with invented times. Only a
   few tests use the real thread, with very short delays.

4. Three servers?
   They share the jobs in a database, and a server claims a job with a
   conditional update before running it. The claim has a time limit, so that
   another server can take over after a crash. Since a job might then run
   twice, jobs should be idempotent.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

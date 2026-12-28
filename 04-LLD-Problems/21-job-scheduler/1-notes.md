# Job Scheduler

**Phase 4 · Weeks 9–10 — Advanced Problems** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The problem

Design a scheduler that runs jobs at given times.

1. Run a job once, at a time or after a delay.
2. Run a job again and again, at an interval.
3. Several jobs can run at once, with a fixed number of workers.
4. Jobs can be cancelled.
5. Failed jobs are tried again.
6. The scheduler can be shut down cleanly.

**Out of scope:** several machines, cron syntax, a user interface.

> **Stop here and try it first.** Design and code it yourself in `practice/`, for 60 to 90 minutes. Then read on and compare. You'll learn far more from the differences than from reading the answer.

## Questions to ask first

- If a repeating job takes longer than its interval, may it overlap with itself? *(No.)*
- If the scheduler was asleep and missed three runs, should all three be made up? *(No, one.)*
- Do jobs have priorities? *(Only when due at the same time.)*

The first two show that you've used a scheduler before. Ask them early.

## Finding the classes

| Class | Responsibility |
|---|---|
| `Job` | What to run, when next, how often, how many failures |
| `Schedule` (Strategy) | When is the next run? Once, or every N seconds |
| `Scheduler` | A heap of jobs by time, and one thread that waits |
| Worker pool | Runs the jobs: `ThreadPoolExecutor` |

## The key decisions

**A heap ordered by the next run.** The scheduler only needs the job at the top.

**Sleep exactly as long as needed.** A loop that checks every 100 ms wastes work and is still inaccurate. Use a `Condition` with a timeout, which also wakes up when an *earlier* job is added:

```python
with self._changed:
    while not self._stopping:
        wait = self._time_until_next_job()
        if wait > 0:
            self._changed.wait(wait)          # or until somebody calls notify()
            continue
        job = self._take_next()
```

**Waiting and working are separate.** The scheduler thread never runs a job itself. A slow job would delay all the others.

**A repeating job goes back into the heap when it has finished.** That way it can't overlap with itself, with no extra locks.

**Cancelling is lazy.** Mark the job, and skip it when it comes up.

**Check the core:** close this file and explain why the scheduler needs a `Condition` rather than `sleep`.

---

## Going deeper

### Fixed rate or fixed delay?

A job every 10 seconds that takes 3 seconds:

- **Fixed rate:** starts at 0, 10, 20. Good for measurements.
- **Fixed delay:** starts at 0, 13, 26. Always 10 seconds of rest.

With a fixed rate, calculate the next time from the *planned* time, not from now. Otherwise small delays add up.

### Follow-ups to expect

- **Survive a restart:** store the jobs in a database, and load them at the start.
- **Several machines:** each job must be claimed by one of them: `UPDATE jobs SET owner = ? WHERE id = ? AND owner IS NULL`. Add a time limit to the claim, in case the owner crashes.
- **Jobs that depend on others:** a graph. Exercise 3.
- **Time limits:** threads can't be stopped from outside in Python. Use processes, or let the job check a flag.

### Common mistakes

- One thread per job that sleeps.
- `time.time()` for delays: use `time.monotonic()`.
- An exception in a job that ends the scheduler thread, so that nothing runs any more.
- Forgetting jobs that are still running at shutdown.

### Testing

Real waiting makes tests slow and unreliable. Separate the *decision* (which jobs are due at time t?) from the *thread*, and test the decision with invented times. The exercises do that.

### As a FastAPI service

Start and stop the scheduler in `lifespan`. With four worker processes you'd have four schedulers, and every job would run four times! Use one separate process, or claims in a database.

## Self-check

- [ ] Can I explain why there's one waiting thread and a pool?
- [ ] Can I explain fixed rate vs fixed delay?
- [ ] Can I say what happens to missed runs?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a scheduler
2. Refactor schedules
3. Build jobs that depend on each other
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

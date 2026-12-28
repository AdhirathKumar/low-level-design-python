# Job Scheduler — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Job Scheduler in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a scheduler

*Tests: time, failures and repeating jobs.*

`run_due(now)` is called regularly. Find **at least 4** problems.

```python
class Scheduler:
    def __init__(self):
        self.jobs = []                       # [next_time, interval, function]

    def add(self, function, when, interval=None):
        self.jobs.append([when, interval, function])
        self.jobs.sort()

    def run_due(self, now):
        for job in self.jobs:
            when, interval, function = job
            if when <= now:
                function()
                if interval:
                    job[0] = now + interval
                else:
                    self.jobs.remove(job)

    def cancel(self, function):
        for job in self.jobs:
            if job[2] == function:
                self.jobs.remove(job)
```

> Hint: add two jobs for the same time. Add two one-time jobs that are both due. Let the first of two jobs raise an error. Call `run_due` a little late every time, and look at when the job runs.

---

## Exercise 2 — Refactor schedules

*Tests: Strategy, and testing without waiting.*

```python
def next_run(job, now):
    if job["type"] == "once":
        return job["at"] if now < job["at"] else None
    elif job["type"] == "every":
        return now + job["seconds"]
    elif job["type"] == "daily":
        today = now // 86400 * 86400 + job["hour"] * 3600
        return today if now < today else today + 86400
```

Times are seconds, and day 0 begins at 0.

Refactor so that:
1. Each kind is a class with `after(now)`, which returns the next time *later than* `now`, or `None`.
2. `Every(seconds, start)` stays on a fixed grid, so runs don't drift.
3. Schedules can be combined: `Until(schedule, end)`, `Skip(schedule, days)` for certain weekdays (day 0 is a Monday), and `Either(a, b)`.
4. `upcoming(schedule, now, count)` lists the next runs, for tests and for showing to users.

---

## Exercise 3 — Build jobs that depend on each other

*Tests: graphs and workers.*

1. `Workflow.add(name, action, after=())`: the job runs when all jobs in `after` have succeeded.
2. Unknown names and circles are found *before* anything runs. The error shows the circle, such as `a -> b -> a`.
3. `run(workers)` runs independent jobs at the same time.
4. If a job fails, all that depend on it, directly or not, are `skipped`. Others still run.
5. `run` returns a dict with the status of every job: `done`, `failed` or `skipped`.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. How does the scheduler know how long to wait?
2. A job takes longer than its interval. What happens?
3. How do you test a scheduler without waiting?
4. Three servers run the same scheduler. How do you make sure each job runs once?

# State — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick State in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a media player

*Tests: status checks that miss cases.*

Rules: only a playing player can be paused; `play` works when stopped or paused; `stop` resets the position; a locked player ignores every action except `unlock`. Find **at least 3** problems.

```python
class Player:
    def __init__(self):
        self.state = "stopped"
        self.position = 0

    def play(self):
        if self.state == "stopped" or "paused":
            self.state = "playing"

    def pause(self):
        self.state = "paused"

    def stop(self):
        if self.state == "playing":
            self.state = "stopped"
            self.position = 0

    def lock(self):
        self.state = "locked"

    def unlock(self):
        if self.state == "locked":
            self.state = "stopped"
```

> Hint: try `play()` on a locked player, `pause()` on a stopped one, and `stop()` on a paused one. Lock a playing player and unlock it.

---

## Exercise 2 — Refactor to a transition table

*Tests: making the rules visible.*

```python
class Ticket:
    def __init__(self):
        self.status = "open"

    def update(self, action):
        if self.status == "open":
            if action == "start":
                self.status = "in_progress"
            elif action == "close":
                self.status = "closed"
        elif self.status == "in_progress":
            if action == "resolve":
                self.status = "resolved"
            elif action == "stop":
                self.status = "open"
        elif self.status == "resolved":
            if action == "close":
                self.status = "closed"
            elif action == "reopen":
                self.status = "open"
```

Refactor so that:
1. Statuses and actions are enums, and the rules are one table.
2. An invalid action raises an error that lists what *is* allowed.
3. `ticket.allowed_actions()` returns the valid actions now.
4. `ticket.history` records each change and can't be modified from outside.

---

## Exercise 3 — Build a vending machine

*Tests: State classes from requirements.*

1. States: `NoCoin`, `HasCoin` and `SoldOut`.
2. `insert(amount)` adds money. `select()` sells one item at a fixed price and returns the change. `cancel()` returns all the money.
3. Selecting without enough money raises an error and keeps the money.
4. Selling the last item moves to `SoldOut`, where inserting money is refused.
5. `refill(count)` works in every state. Refilling a sold-out machine makes it usable again.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. What problem does State solve?
2. When is a transition table better than state classes?
3. How is State different from Strategy?
4. Should an invalid action raise or be ignored?

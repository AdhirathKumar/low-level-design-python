# Command — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Command in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a drawing app

*Tests: undo and redo that lie.*

After any mix of undo and redo, the shape must be exactly where it was at that point. Find **at least 3** problems.

```python
class Shape:
    def __init__(self):
        self.x = 0
        self.colour = "black"

class Move:
    def __init__(self, shape, dx):
        self.shape, self.dx = shape, dx

    def execute(self):
        self.shape.x += self.dx

    def undo(self):
        self.shape.x = 0

class Paint:
    def __init__(self, shape, colour):
        self.shape, self.colour = shape, colour
        self.old = shape.colour

    def execute(self):
        self.shape.colour = self.colour

    def undo(self):
        self.shape.colour = self.old

class Canvas:
    def __init__(self):
        self.done, self.undone = [], []

    def run(self, command):
        command.execute()
        self.done.append(command)

    def undo(self):
        command = self.done.pop()
        command.undo()
        self.undone.append(command)

    def redo(self):
        command = self.undone.pop()
        command.execute()
        self.done.append(command)
```

> Hint: move twice and undo once. Create two `Paint` commands before running either. Undo, run something new, then redo.

---

## Exercise 2 — Refactor a remote control

*Tests: replacing an `if` chain with commands.*

```python
class Remote:
    def __init__(self, light, fan):
        self.light, self.fan = light, fan

    def press(self, button):
        if button == 1:
            self.light["on"] = True
        elif button == 2:
            self.light["on"] = False
        elif button == 3:
            self.fan["speed"] = min(self.fan["speed"] + 1, 3)
```

Refactor so that:
1. Any command can be assigned to any button at runtime.
2. An unassigned button does nothing.
3. The remote has an undo button that reverses the last press.
4. Undoing "fan faster" at maximum speed leaves the fan at maximum.

---

## Exercise 3 — Build bank transactions with rollback

*Tests: macro commands.*

1. `Account(name, balance)` with `deposit` and `withdraw`. Overdrawing raises `InsufficientFunds`.
2. Commands `Deposit(account, amount)` and `Withdraw(account, amount)` with undo.
3. `Transaction(commands)` is itself a command. If one step fails, the completed steps are undone in reverse order, and the error is raised again.
4. `transfer(source, target, amount)` returns a `Transaction`.
5. Show that a failed three-step transaction leaves every balance unchanged.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. Why turn an action into an object?
2. How do you implement undo and redo?
3. Command or Memento for undo: how do you choose?
4. When is Command more than you need?

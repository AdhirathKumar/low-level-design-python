# Abstract Factory — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Abstract Factory in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a UI toolkit

*Tests: families that get mixed.*

Every widget on a screen should come from the same theme. Find **at least 3** problems.

```python
class DarkButton:
    def draw(self): return "dark button"

class DarkInput:
    def draw(self): return "dark input"

class LightButton:
    def draw(self): return "light button"

class LightInput:
    def render(self): return "light input"

class DarkFactory:
    def button(self): return DarkButton()
    def input(self): return DarkInput()

class LightFactory:
    def button(self): return LightButton()
    def input(self): return DarkInput()

class LoginScreen:
    def __init__(self, factory):
        self.widgets = [factory.input(), factory.button()]

    def add_help(self):
        self.widgets.append(DarkButton())

    def draw(self):
        return [w.draw() for w in self.widgets]
```

> Hint: draw a light login screen. Then "fix" what you see, and draw it again.

---

## Exercise 2 — Refactor scattered region checks

*Tests: turning parallel `if` chains into families.*

```python
def tax(region, amount):
    if region == "IN":
        return amount * 18 // 100
    elif region == "UK":
        return amount * 20 // 100

def format_money(region, amount):
    if region == "IN":
        return f"INR {amount}"
    elif region == "UK":
        return f"GBP {amount}"

def invoice(region, amount):
    return f"{format_money(region, amount)} + tax {format_money(region, tax(region, amount))}"
```

Refactor so that:
1. Each region is one family: a tax rule and a money formatter.
2. `invoice` has no region checks.
3. An unknown region fails with a clear error instead of printing `None`.
4. Adding the US (tax 0, `USD`) touches no existing class.

---

## Exercise 3 — Build a game world

*Tests: the pattern from requirements.*

1. A `WorldFactory` creates a `Hero`, an `Enemy` and a `Weapon`.
2. `MedievalFactory` gives a Knight, a Dragon and a Sword (12 damage). `SpaceFactory` gives a Pilot, an Alien and a Laser (20 damage).
3. `Game(factory).fight()` returns text such as `"Knight hits Dragon with Sword for 12"`.
4. `Game` mentions no concrete class.
5. Add a third world using a frozen dataclass of values instead of new factory classes. Which version do you prefer, and why?

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. How does Abstract Factory differ from Factory Method?
2. What does it protect you from?
3. What change is painful with this pattern?
4. How would you do it with less code in Python?

# Bridge — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Bridge in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a remote control

*Tests: a bridge that leaks.*

Any remote should work with any device. Find **at least 3** problems.

```python
class TV:
    def __init__(self):
        self.on = False
        self.volume = 10

    def set_volume(self, value):
        self.volume = value

class Radio:
    def __init__(self):
        self.on = False
        self.volume = 5

    def change_volume(self, value):
        self.volume = value

class Remote:
    def __init__(self, device):
        self.device = device

    def toggle(self):
        self.device.on = not self.device.on

    def volume_up(self):
        if isinstance(self.device, TV):
            self.device.set_volume(self.device.volume + 1)

class MuteRemote(Remote):
    def __init__(self):
        super().__init__(TV())

    def mute(self):
        self.device.volume = 0
```

> Hint: turn a radio up. Then try to get a mute button for a radio.

---

## Exercise 2 — Refactor a class explosion

*Tests: finding the two dimensions.*

```python
class SalesCsv:
    def run(self): return "month,total\nJan,100"

class SalesText:
    def run(self): return "month=Jan total=100"

class StockCsv:
    def run(self): return "item,left\npen,7"

class StockText:
    def run(self): return "item=pen left=7"
```

Refactor so that:
1. Reports and formats are separate hierarchies.
2. The four outputs stay exactly the same.
3. Adding a JSON format is one class, and adding a "Refunds" report is one class.

---

## Exercise 3 — Build a drawing tool

*Tests: a bridge from requirements.*

1. A `Renderer` with one low-level operation, `line(x1, y1, x2, y2)`.
2. `TextRenderer` records lines such as `"line 0,0 -> 2,0"`. `SvgRenderer` records `<line …/>` tags. Both have `output()`.
3. Shapes `Rectangle(x, y, width, height)` and `Triangle(p1, p2, p3)` draw themselves with lines only.
4. `shape.scaled(factor)` returns a new shape with the same renderer. Scale around the origin.
5. Shapes never check which renderer they have.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. What problem does Bridge solve?
2. How is it different from Strategy?
3. How is it different from Adapter?
4. How do you spot that you need it?

# Flyweight — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Flyweight in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a text editor

*Tests: sharing the wrong things.*

Characters with the same letter and font should share one `Glyph`. Find **at least 3** problems.

```python
class Glyph:
    def __init__(self, char, font):
        self.char = char
        self.font = font
        self.row = 0
        self.col = 0

    def make_bold(self):
        self.font += "-bold"

class GlyphFactory:
    def __init__(self):
        self.pool = {}

    def get(self, char, font):
        if char not in self.pool:
            self.pool[char] = Glyph(char, font)
        return self.pool[char]

def place(factory, text, font):
    placed = []
    for col, char in enumerate(text):
        glyph = factory.get(char, font)
        glyph.col = col
        placed.append(glyph)
    return placed
```

> Hint: place `"aba"` and print each column. Ask for `"a"` in two fonts. Make one glyph bold.

---

## Exercise 2 — Refactor a memory-hungry marker list

*Tests: splitting state.*

```python
class Marker:
    def __init__(self, lat, lon, category):
        self.lat = lat
        self.lon = lon
        self.category = category
        self.icon = f"icon-{category}" * 1000       # pretend: image data
        self.colour = {"food": "red", "fuel": "blue"}[category]

markers = [Marker(i, i, "food" if i % 2 else "fuel") for i in range(1000)]
```

Refactor so that:
1. Icon data exists once per category.
2. `marker.icon` and `marker.colour` still work for callers.
3. Markers use `__slots__`.
4. Shared data can't be changed through a marker.

---

## Exercise 3 — Build a chess piece pool

*Tests: the pattern from requirements.*

1. `PieceType(colour, kind)` is immutable and has a `symbol`: upper case for white, lower case for black (`K Q R B N P`).
2. `PieceTypes.get(colour, kind)` always returns the same object for the same arguments.
3. A `Board` maps squares to piece types. `setup()` places all 32 pieces using exactly 12 `PieceType` objects.
4. `move(start, end)` moves a piece without creating a piece type.
5. 100 boards after `setup()` still use 12 piece types in total.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. What are intrinsic and extrinsic state?
2. Why must a flyweight be immutable?
3. How is Flyweight different from Singleton?
4. When is it not worth using?

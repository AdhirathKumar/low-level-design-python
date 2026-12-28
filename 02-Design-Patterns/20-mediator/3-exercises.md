# Mediator — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Mediator in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in an air traffic tower

*Tests: a mediator that's bypassed or gets stuck.*

Only one plane may use the runway, and waiting planes land in the order they asked. Find **at least 3** problems.

```python
class Tower:
    def __init__(self):
        self.runway = None
        self.waiting = []

    def request(self, plane):
        if self.runway is None:
            self.runway = plane
            plane.land()
        else:
            self.waiting.append(plane)

    def cleared(self, plane):
        self.runway = None
        if self.waiting:
            self.waiting.pop().land()

class Plane:
    def __init__(self, name, tower, others):
        self.name = name
        self.tower = tower
        self.others = others
        self.landed = False

    def land(self):
        self.landed = True

    def emergency(self):
        for plane in self.others:
            plane.landed = False
        self.land()
```

> Hint: let one plane land and two wait, then clear the runway. Which one lands? What does the tower think is on the runway?

---

## Exercise 2 — Refactor form fields that know each other

*Tests: moving interaction rules into one place.*

```python
class Checkbox:
    def __init__(self):
        self.checked = False
        self.address_field = None
        self.submit = None

    def toggle(self):
        self.checked = not self.checked
        self.address_field.enabled = not self.checked      # "same as billing"
        self.submit.enabled = self.checked or bool(self.address_field.text)

class AddressField:
    def __init__(self):
        self.text, self.enabled = "", True
        self.checkbox = None
        self.submit = None

    def type(self, text):
        self.text = text
        self.submit.enabled = self.checkbox.checked or bool(text)

class SubmitButton:
    def __init__(self):
        self.enabled = False
```

Refactor so that:
1. No field holds a reference to another field.
2. All the rules are in a `CheckoutForm` mediator.
3. Typing into a disabled address field does nothing.
4. The rule for enabling the button exists once.

---

## Exercise 3 — Build an auction house

*Tests: the pattern from requirements.*

1. `Bidder(name, budget)` can `bid(amount)` and remembers the messages it receives.
2. `AuctionHouse` is the mediator: it registers bidders and has `start(item, minimum)` and `close()`.
3. A bid must beat the highest one, or meet the minimum, and must be within the bidder's budget. Otherwise it's refused with an error.
4. After each accepted bid, everyone *except* the bidder is told. The price is shown, but not the bidder's name.
5. `close()` returns the winner's name and the price, or `None`, and takes the money from the winner's budget.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. What problem does Mediator solve?
2. How is it different from Observer?
3. How is it different from Facade?
4. What's the main risk, and how do you limit it?

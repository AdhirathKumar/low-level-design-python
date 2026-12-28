# Visitor — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Visitor in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in an expression visitor

*Tests: walking and dispatching correctly.*

`2 + 3 * 4` should evaluate to 14, and `Counter` should count **numbers** only. Find **at least 3** problems.

```python
class Number:
    def __init__(self, value): self.value = value
    def accept(self, visitor): return visitor.visit_number(self)

class Add:
    def __init__(self, left, right): self.left, self.right = left, right
    def accept(self, visitor):
        self.left.accept(visitor)
        self.right.accept(visitor)
        return visitor.visit_add(self)

class Multiply:
    def __init__(self, left, right): self.left, self.right = left, right
    def accept(self, visitor):
        self.left.accept(visitor)
        self.right.accept(visitor)
        return visitor.visit_add(self)

class Evaluate:
    def visit_number(self, node): return node.value
    def visit_add(self, node):
        return node.left.accept(self) + node.right.accept(self)
    def visit_multiply(self, node):
        return node.left.accept(self) * node.right.accept(self)

class Counter:
    total = 0
    def visit_number(self, node): Counter.total += 1
    def visit_add(self, node):
        node.left.accept(self)
        node.right.accept(self)

tree = Add(Number(2), Multiply(Number(3), Number(4)))
```

> Hint: evaluate the tree. Then count its numbers, twice, with two counters.

---

## Exercise 2 — Refactor operations out of the products

*Tests: separating operations from types.*

```python
class Book:
    def __init__(self, price, pages): self.price, self.pages = price, pages
    def tax(self): return 0
    def shipping(self): return 20 + self.pages // 10
    def label(self): return f"BOOK {self.pages}p"

class Phone:
    def __init__(self, price, imei): self.price, self.imei = price, imei
    def tax(self): return self.price * 18 // 100
    def shipping(self): return 100
    def label(self): return f"PHONE {self.imei}"
```

Refactor so that:
1. The product classes hold only data.
2. Tax, shipping and labels are separate operations. Use `singledispatch` for at least one, and a visitor class for at least one.
3. Adding an "insurance" operation touches no existing code.
4. An unsupported product raises a clear error.

---

## Exercise 3 — Build file system reports

*Tests: visitors that collect results.*

1. `File(name, size)` and `Folder(name, children)` have only `accept`.
2. `TotalSize` adds up all file sizes.
3. `LargestFile` finds the biggest file, or `None`.
4. `TreePrinter` produces indented lines, so it must track the depth.
5. Decide who visits the children, elements or visitors, and explain why the printer affects that choice.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. What does Visitor make easy, and what does it make hard?
2. What is double dispatch?
3. How do you do this in Python without `accept`?
4. Would you use Visitor for chess pieces? Why?

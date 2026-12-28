# Library Management — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Library Management in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a library model

*Tests: finding modelling mistakes, not only coding mistakes.*

Find **at least 4** problems.

```python
class Book:
    def __init__(self, isbn, title, copies):
        self.isbn = isbn
        self.title = title
        self.copies = copies
        self.borrowed_by = None
        self.due_day = None

class Library:
    def __init__(self, books):
        self.books = {b.isbn: b for b in books}
        self.reserved = {}

    def borrow(self, isbn, member, today):
        book = self.books[isbn]
        if book.copies > 0:
            book.copies -= 1
            book.borrowed_by = member
            book.due_day = today + 14
            return True
        self.reserved[isbn] = member
        return False

    def give_back(self, isbn, today):
        book = self.books[isbn]
        book.copies += 1
        return (today - book.due_day) * 5
```

> Hint: two members borrow the same title on different days. Return one early. Let two members reserve.

---

## Exercise 2 — Refactor member types

*Tests: policies instead of type checks.*

```python
class Rules:
    def max_loans(self, member):
        if member["type"] == "student":
            return 3
        elif member["type"] == "teacher":
            return 10
        return 1

    def days(self, member):
        if member["type"] == "student":
            return 14
        elif member["type"] == "teacher":
            return 60
        return 7

    def fine(self, member, days_late):
        if member["type"] == "teacher":
            return 0
        return days_late * 5
```

Refactor so that:
1. Everything about one member type is in one place.
2. Adding a "child" type (2 loans, 21 days, fine 1 per day, at most 20) edits no existing class.
3. A member can change type without creating a new member.
4. An unknown type is an error, not a silent default.

---

## Exercise 3 — Build a reservation desk

*Tests: queues with time limits.*

1. `reserve(member, today)` adds the member to a waiting list and returns their position. Reserving twice is an error.
2. `copy_returned(barcode, today)` holds the copy for the first in line for 3 days, or returns `None` if nobody's waiting.
3. `collect(member, today)` gives the member the held copy, or raises an error.
4. If it isn't collected in time, the copy goes to the next person, and the first one loses their place. `advance(today)` handles this, including several days at once.
5. `cancel(member)` works while waiting and while a copy is held.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. Why separate `Book`, `Copy` and `Loan`?
2. What happens, step by step, when a reserved book is returned?
3. How would you support different member types?
4. How would you make search fast for a million books?

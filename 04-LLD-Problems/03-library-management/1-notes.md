# Library Management

**Phase 4 · Week 6 — Easy Problems** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The problem

Design the system for a public library.

1. A book has an ISBN, a title and an author. The library may own several **copies** of it.
2. A member can borrow up to 3 copies, for 14 days each.
3. Returning late costs a fine per day.
4. If every copy is out, a member can reserve the book. The first in line gets the next returned copy.
5. Members can search by title or author.

**Out of scope:** e-books, payments, several branches.

> **Stop here and try it first.** Design and code it yourself in `practice/`, for 60 to 90 minutes. Then read on and compare. You'll learn far more from the differences than from reading the answer.

## Questions to ask first

- Does a returned copy go straight to the first person waiting? *(It's held for them, and they're told.)*
- Can a member with unpaid fines borrow? *(No.)*
- Can someone borrow two copies of the same book? *(No.)*

## The insight: a book is not a copy

This is what interviewers look for. "Dune" is a **title**. The three physical objects on the shelf are **copies**, each with its own status and borrower. If you put `is_borrowed` on `Book`, the design fails at the second copy.

| Class | Responsibility |
|---|---|
| `Book` | ISBN, title, author: a value object |
| `Copy` | One physical item: a barcode and a book |
| `Member` | Identity and unpaid fines |
| `Loan` | Who has which copy, and until when |
| `Library` | The facade: borrow, return, reserve, search |

```mermaid
classDiagram
    Book "1" <-- "many" Copy
    Loan --> Copy
    Loan --> Member
    Library o-- Copy
    Library o-- Loan
    Library o-- Member
```

## The key decisions

**`Loan` is a class.** "Asha has copy C7 until the 15th" is information about the *relationship*. It belongs to neither the member nor the copy.

**Reservations are a `deque` per ISBN.** People wait for the title, not for a certain copy.

**When a copy comes back,** the library checks the queue. If someone's waiting, the copy is held for that member instead of going back on the shelf.

**Dates are passed in,** so tests can simulate three weeks in a millisecond.

**Check the core:** close this file and explain why `Book`, `Copy` and `Loan` are three classes.

---

## Going deeper

### Follow-ups to expect

- **Different member types** (student, staff): give the member a `Policy` with limits, instead of subclasses with `if` checks.
- **Reminders before the due date:** a daily job finds loans that are due soon and sends events (Observer).
- **Lost copies:** a status on `Copy`, and it can no longer be borrowed.
- **Fast search:** an index by word, or a trie for prefixes.

### Common mistakes

- `book.available_count` stored separately from the copies. The two will disagree; count the copies instead.
- A god class `Library` with fine calculation, search and notifications inside.
- Letting someone else take a copy that's being held.

### Concurrency

Two members can't take the same physical copy at the desk, but online they can both click on the last one. Borrowing must check and assign under one lock, or with a unique constraint on active loans per copy.

### As a FastAPI service

`POST /loans`, `DELETE /loans/{barcode}`, `POST /books/{isbn}/reservations`. The rules stay in `Library`; routes only translate errors into status codes.

## Self-check

- [ ] Can I explain Book vs Copy vs Loan?
- [ ] Can I walk through a return when someone is waiting?
- [ ] Can I add a student policy without subclassing?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a library model
2. Refactor member types
3. Build a reservation desk
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

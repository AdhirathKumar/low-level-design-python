"""Library Management in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

from collections import defaultdict, deque
from dataclasses import dataclass
from datetime import date, timedelta


class LibraryError(Exception):
    pass


@dataclass(frozen=True)
class Book:
    isbn: str
    title: str
    author: str


@dataclass(frozen=True)
class Copy:
    barcode: str
    book: Book


@dataclass
class Member:
    member_id: str
    name: str
    unpaid_fines: int = 0


@dataclass(frozen=True)
class Loan:
    copy: Copy
    member: Member
    due: date


class Library:
    MAX_LOANS = 3
    LOAN_PERIOD = timedelta(days=14)
    FINE_PER_DAY = 5

    def __init__(self) -> None:
        self._books: dict[str, Book] = {}
        self._members: dict[str, Member] = {}
        self._on_shelf: defaultdict[str, list[Copy]] = defaultdict(list)
        self._loans: dict[str, Loan] = {}  # barcode -> loan
        self._waiting: defaultdict[str, deque[str]] = defaultdict(deque)
        self._held: dict[tuple[str, str], Copy] = {}  # (isbn, member id) -> copy

    def add_copy(self, copy: Copy) -> None:
        self._books[copy.book.isbn] = copy.book
        self._place(copy)

    def add_member(self, member: Member) -> None:
        self._members[member.member_id] = member

    def search(self, text: str) -> list[Book]:
        text = text.lower()
        return [b for b in self._books.values() if text in b.title.lower() or text in b.author.lower()]

    def borrow(self, member_id: str, isbn: str, today: date) -> Loan:
        member = self._members[member_id]
        mine = [loan for loan in self._loans.values() if loan.member is member]
        if member.unpaid_fines:
            raise LibraryError(f"pay {member.unpaid_fines} in fines first")
        if len(mine) >= self.MAX_LOANS:
            raise LibraryError(f"limit of {self.MAX_LOANS} loans reached")
        if any(loan.copy.book.isbn == isbn for loan in mine):
            raise LibraryError("you already have this book")
        loan = Loan(self._take_copy(member_id, isbn), member, today + self.LOAN_PERIOD)
        self._loans[loan.copy.barcode] = loan
        return loan

    def _take_copy(self, member_id: str, isbn: str) -> Copy:
        if (isbn, member_id) in self._held:
            return self._held.pop((isbn, member_id))
        if not self._on_shelf[isbn]:
            raise LibraryError("no copy available, reserve it instead")
        return self._on_shelf[isbn].pop()

    def give_back(self, barcode: str, today: date) -> int:
        loan = self._loans.pop(barcode, None)
        if loan is None:
            raise LibraryError(f"{barcode} is not on loan")
        fine = max(0, (today - loan.due).days) * self.FINE_PER_DAY
        loan.member.unpaid_fines += fine
        self._place(loan.copy)
        return fine

    def _place(self, copy: Copy) -> None:
        """Hold the copy for the first person waiting, or put it on the shelf."""
        isbn = copy.book.isbn
        if self._waiting[isbn]:
            member_id = self._waiting[isbn].popleft()
            self._held[(isbn, member_id)] = copy
            print(f"  [message to {self._members[member_id].name}] {copy.book.title} is ready")
        else:
            self._on_shelf[isbn].append(copy)

    def reserve(self, member_id: str, isbn: str) -> int:
        if isbn not in self._books:
            raise LibraryError("unknown book")
        if self._on_shelf[isbn]:
            raise LibraryError("a copy is on the shelf, borrow it")
        if member_id in self._waiting[isbn] or (isbn, member_id) in self._held:
            raise LibraryError("already reserved")
        self._waiting[isbn].append(member_id)
        return len(self._waiting[isbn])


def main() -> None:
    library, dune = Library(), Book("111", "Dune", "Herbert")
    library.add_copy(Copy("C1", dune))
    for member in (Member("m1", "Asha"), Member("m2", "Ravi"), Member("m3", "Mira")):
        library.add_member(member)
    start = date(2026, 1, 1)

    def attempt(label: str, action) -> None:
        try:
            print(f"  {label}: {action()}")
        except LibraryError as error:
            print(f"  {label}: refused ({error})")

    print("Demo 1: one copy, three readers")
    attempt("Asha borrows, due", lambda: library.borrow("m1", "111", start).due)
    attempt("Ravi borrows", lambda: library.borrow("m2", "111", start))
    attempt("Ravi reserves, place", lambda: library.reserve("m2", "111"))

    print("\nDemo 2: a late return goes to the person waiting")
    attempt("Asha returns 3 days late, fine", lambda: library.give_back("C1", start + timedelta(days=17)))
    attempt("Mira tries to borrow the held copy", lambda: library.borrow("m3", "111", start))
    attempt("Ravi borrows, due", lambda: library.borrow("m2", "111", start + timedelta(days=18)).due)
    attempt("Asha borrows again", lambda: library.borrow("m1", "111", start))

    print("\nDemo 3: search")
    print(f"  {[book.title for book in library.search('herb')]}")


if __name__ == "__main__":
    main()

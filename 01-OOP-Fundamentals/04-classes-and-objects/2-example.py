"""Classes & Objects in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

from dataclasses import dataclass, field


# Demo 1 (Steps 1 and 2): per-object state vs shared state.
class LeakyBook:
    tags: list[str] = []  # shared by every LeakyBook


class Book:
    MAX_LOAN_DAYS = 14  # a constant is fine to share

    def __init__(self, isbn: str, title: str, copies: int = 1) -> None:
        self.isbn = isbn
        self.title = title
        self.copies = copies

    def borrow(self) -> None:
        if self.copies == 0:
            raise ValueError("no copies left")
        self.copies -= 1

    # Demo 2 (Step 3): readable, comparable, hashable.
    def __repr__(self) -> str:
        return f"Book({self.isbn!r}, {self.title!r})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Book):
            return NotImplemented
        return self.isbn == other.isbn

    def __hash__(self) -> int:
        return hash(self.isbn)


# Demo 3 (Step 4): the same convenience for free.
@dataclass
class Member:
    member_id: int
    name: str
    borrowed: list[Book] = field(default_factory=list)


# Demo 4 (Going deeper): instance, class and static methods.
class Temperature:
    def __init__(self, celsius: float) -> None:
        self.celsius = celsius

    def is_hot(self) -> bool:
        return self.celsius > 30

    @classmethod
    def from_fahrenheit(cls, fahrenheit: float) -> "Temperature":
        return cls((fahrenheit - 32) * 5 / 9)

    @staticmethod
    def is_valid(celsius: float) -> bool:
        return celsius >= -273.15


def main() -> None:
    print("Demo 1: a class-level list is shared")
    a, b = LeakyBook(), LeakyBook()
    a.tags.append("python")
    print(f"  b.tags = {b.tags}  <- b never got a tag")
    book = Book("111", "Fluent Python")
    book.borrow()
    try:
        book.borrow()
    except ValueError as error:
        print(f"  second borrow: blocked ({error})")

    print("\nDemo 2: equality by ISBN")
    print(f"  {book!r} == same ISBN: {book == Book('111', 'Another printing')}")
    print(f"  books in a set: {len({book, Book('111', 'x'), Book('222', 'y')})}")

    print("\nDemo 3: a dataclass writes __init__, __repr__ and __eq__")
    asha = Member(1, "Asha")
    asha.borrowed.append(book)
    print(f"  {asha}")
    print(f"  a new member has their own list: {Member(2, 'Ravi').borrowed}")

    print("\nDemo 4: three kinds of method")
    print(f"  {Temperature.from_fahrenheit(212).celsius} is hot: {Temperature(100).is_hot()}")
    print(f"  is_valid(-300): {Temperature.is_valid(-300)}")


if __name__ == "__main__":
    main()

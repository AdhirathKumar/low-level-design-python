"""HashMap / HashSet in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

from collections import Counter, defaultdict
from dataclasses import dataclass


@dataclass(frozen=True)
class Book:
    isbn: str
    title: str
    author: str


# Demo 1 (Step 2): two indexes, updated together in one class.
class Library:
    def __init__(self) -> None:
        self._by_isbn: dict[str, Book] = {}
        self._by_author: defaultdict[str, set[str]] = defaultdict(set)

    def add(self, book: Book) -> None:
        self.remove(book.isbn)  # replacing a book must also fix the author index
        self._by_isbn[book.isbn] = book
        self._by_author[book.author].add(book.isbn)

    def remove(self, isbn: str) -> None:
        book = self._by_isbn.pop(isbn, None)
        if book is not None:
            self._by_author[book.author].discard(isbn)

    def by_author(self, author: str) -> list[Book]:
        # .get() on purpose: self._by_author[author] would create an entry.
        return [self._by_isbn[isbn] for isbn in sorted(self._by_author.get(author, ()))]


# Demo 2 (Step 3): a value object as a key.
@dataclass(frozen=True)
class Seat:
    row: str
    number: int


def main() -> None:
    print("Demo 1: search by author without scanning every book")
    library = Library()
    library.add(Book("1", "Emma", "Austen"))
    library.add(Book("2", "Persuasion", "Austen"))
    library.add(Book("3", "Dracula", "Stoker"))
    library.remove("1")
    print(f"  Austen: {[book.title for book in library.by_author('Austen')]}")
    print(f"  Nobody: {library.by_author('Nobody')}")

    print("\nDemo 2: equal keys find the same entry")
    prices = {Seat("A", 1): 500}
    print(f"  {prices[Seat('A', 1)]}")
    try:
        prices[["A", 1]] = 1
    except TypeError as error:
        print(f"  a list as a key: {error}")

    print("\nDemo 3: counting and grouping")
    words = "to be or not to be".split()
    print(f"  {Counter(words).most_common(2)}")
    groups: defaultdict[int, list[str]] = defaultdict(list)
    for word in words:
        groups[len(word)].append(word)
    print(f"  by length: {dict(groups)}")


if __name__ == "__main__":
    main()

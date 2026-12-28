"""PhoneBook in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

import itertools
from collections.abc import Iterable, Iterator
from dataclasses import dataclass


class PhoneBookError(Exception):
    pass


@dataclass(frozen=True)
class PhoneNumber:
    digits: str

    @classmethod
    def parse(cls, text: str) -> "PhoneNumber":
        digits = "".join(char for char in text if char.isdigit())
        if len(digits) == 12 and digits.startswith("91"):
            digits = digits[2:]  # the country code is optional
        if len(digits) != 10:
            raise PhoneBookError(f"not a phone number: {text!r}")
        return cls(digits)


@dataclass(frozen=True)
class Contact:
    contact_id: int
    name: str
    numbers: frozenset[PhoneNumber]

    def words(self) -> list[str]:
        return self.name.lower().split()


class TrieNode:
    def __init__(self) -> None:
        self.children: dict[str, TrieNode] = {}
        self.ids: set[int] = set()  # contacts with a word that ends here


class NameIndex:
    """Finds contacts by the start of any word in their name."""

    def __init__(self) -> None:
        self._root = TrieNode()

    def add(self, word: str, contact_id: int) -> None:
        node = self._root
        for char in word:
            node = node.children.setdefault(char, TrieNode())
        node.ids.add(contact_id)

    def remove(self, word: str, contact_id: int) -> None:
        path = [self._root]
        for char in word:
            path.append(path[-1].children[char])
        path[-1].ids.discard(contact_id)
        for parent, char, node in zip(reversed(path[:-1]), reversed(word), reversed(path[1:])):
            if node.children or node.ids:
                break
            del parent.children[char]

    def search(self, prefix: str) -> Iterator[int]:
        node = self._root
        for char in prefix:
            if char not in node.children:
                return
            node = node.children[char]
        stack = [node]
        while stack:
            node = stack.pop()
            yield from node.ids
            stack.extend(node.children.values())


class PhoneBook:
    def __init__(self) -> None:
        self._contacts: dict[int, Contact] = {}
        self._by_number: dict[PhoneNumber, int] = {}
        self._by_name = NameIndex()
        self._ids = itertools.count(1)

    def add(self, name: str, numbers: Iterable[str]) -> Contact:
        contact = self._build(next(self._ids), name, numbers)
        self._index(contact)
        return contact

    def update(self, contact_id: int, name: str, numbers: Iterable[str]) -> Contact:
        old = self.get(contact_id)
        new = self._build(contact_id, name, numbers)  # may fail: nothing changed yet
        self._unindex(old)
        self._index(new)
        return new

    def delete(self, contact_id: int) -> None:
        self._unindex(self.get(contact_id))

    def get(self, contact_id: int) -> Contact:
        if contact_id not in self._contacts:
            raise PhoneBookError(f"no contact {contact_id}")
        return self._contacts[contact_id]

    def _build(self, contact_id: int, name: str, numbers: Iterable[str]) -> Contact:
        contact = Contact(contact_id, name.strip(), frozenset(map(PhoneNumber.parse, numbers)))
        if not contact.name or not contact.numbers:
            raise PhoneBookError("a contact needs a name and a number")
        for number in contact.numbers:
            if self._by_number.get(number, contact_id) != contact_id:
                raise PhoneBookError(f"{number.digits} belongs to another contact")
        return contact

    # The only two places that change the indexes. They mirror each other.
    def _index(self, contact: Contact) -> None:
        self._contacts[contact.contact_id] = contact
        for number in contact.numbers:
            self._by_number[number] = contact.contact_id
        for word in contact.words():
            self._by_name.add(word, contact.contact_id)

    def _unindex(self, contact: Contact) -> None:
        del self._contacts[contact.contact_id]
        for number in contact.numbers:
            del self._by_number[number]
        for word in set(contact.words()):
            self._by_name.remove(word, contact.contact_id)

    def search(self, prefix: str) -> list[Contact]:
        ids = set(self._by_name.search(prefix.strip().lower()))
        return sorted((self._contacts[i] for i in ids), key=lambda c: (c.name.lower(), c.contact_id))

    def who_is(self, number: str) -> Contact | None:
        contact_id = self._by_number.get(PhoneNumber.parse(number))
        return None if contact_id is None else self._contacts[contact_id]


def main() -> None:
    book = PhoneBook()
    asha = book.add("Asha Rao", ["98000 00001"])
    book.add("Ashok", ["9800000002", "9800000003"])
    book.add("Mira Rao", ["9800000004"])

    print("Demo 1: search by the start of any word")
    for prefix in ("ash", "RAO", "x"):
        print(f"  {prefix!r}: {[contact.name for contact in book.search(prefix)]}")

    print("\nDemo 2: caller ID, however the number is written")
    print(f"  +91-98000-00003 is {book.who_is('+91-98000-00003').name}")

    print("\nDemo 3: an update changes every index")
    book.update(asha.contact_id, "Asha Iyer", ["9800000009"])
    print(f"  old number: {book.who_is('9800000001')}, 'rao': {[c.name for c in book.search('rao')]}")
    print(f"  new number: {book.who_is('9800000009').name}")

    print("\nDemo 4: a failed change leaves everything as it was")
    try:
        book.update(asha.contact_id, "Asha", ["9800000004"])
    except PhoneBookError as error:
        print(f"  {error}; still {book.who_is('9800000009').name}")


if __name__ == "__main__":
    main()

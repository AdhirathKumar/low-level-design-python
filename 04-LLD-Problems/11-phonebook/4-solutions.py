"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

from collections import defaultdict
from dataclasses import dataclass, field


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. The name is the key, so a second Asha replaces the first.
#   2. rename() doesn't update `names`: caller ID shows the old name.
#   3. delete() doesn't update `names` either: a deleted contact still calls.
#   4. Numbers aren't normalised, so the same number written with a space
#      isn't found.
#   5. search() checks every contact, and is case-sensitive.
#   6. add() stores the caller's own list, which can change later.
#   The example file shows the full fix. Here is the core of it: ids as keys,
#   and one pair of methods that changes the indexes.
# ---------------------------------------------------------------------------
class PhoneBook:
    def __init__(self) -> None:
        self._contacts: dict[int, tuple[str, frozenset[str]]] = {}
        self._by_number: dict[str, int] = {}
        self._next_id = 1

    @staticmethod
    def _normalise(number: str) -> str:
        return "".join(char for char in number if char.isdigit())[-10:]

    def add(self, name: str, numbers: list[str]) -> int:
        contact_id, self._next_id = self._next_id, self._next_id + 1
        self._put(contact_id, name, frozenset(map(self._normalise, numbers)))
        return contact_id

    def _put(self, contact_id: int, name: str, numbers: frozenset[str]) -> None:
        self._contacts[contact_id] = (name, numbers)
        self._by_number.update(dict.fromkeys(numbers, contact_id))

    def _take(self, contact_id: int) -> tuple[str, frozenset[str]]:
        name, numbers = self._contacts.pop(contact_id)
        for number in numbers:
            del self._by_number[number]
        return name, numbers

    def rename(self, contact_id: int, name: str) -> None:
        _, numbers = self._take(contact_id)
        self._put(contact_id, name, numbers)

    def delete(self, contact_id: int) -> None:
        self._take(contact_id)

    def who_is(self, number: str) -> str | None:
        contact_id = self._by_number.get(self._normalise(number))
        return None if contact_id is None else self._contacts[contact_id][0]


# ---------------------------------------------------------------------------
# Exercise 2: importing with value objects
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class PhoneNumber:
    digits: str

    @classmethod
    def parse(cls, text: str) -> "PhoneNumber":
        cleaned = text.strip().replace(" ", "").replace("-", "").removeprefix("+91")
        if not cleaned.isdigit() or len(cleaned) != 10:
            raise ValueError(f"{text.strip()!r} is not a 10-digit number")
        return cls(cleaned)


@dataclass(frozen=True)
class ContactName:
    key: str                                     # used to compare
    display: str = field(compare=False)          # used to show

    @classmethod
    def parse(cls, text: str) -> "ContactName":
        display = " ".join(text.split())
        if not display:
            raise ValueError("the name is empty")
        return cls(display.lower(), display)


@dataclass
class ImportResult:
    contacts: dict[ContactName, list[PhoneNumber]] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)


def import_contacts(lines: list[str]) -> ImportResult:
    result = ImportResult()
    for line_number, line in enumerate(lines, start=1):
        try:
            name_text, comma, number_text = line.partition(",")
            if not comma:
                raise ValueError("no comma found")
            name, number = ContactName.parse(name_text), PhoneNumber.parse(number_text)
        except ValueError as error:
            result.errors.append(f"line {line_number}: {error}")
            continue
        numbers = result.contacts.setdefault(name, [])
        if number not in numbers:
            numbers.append(number)
    return result


# ---------------------------------------------------------------------------
# Exercise 3: a trie of digits
# ---------------------------------------------------------------------------
KEYS = {"2": "abc", "3": "def", "4": "ghi", "5": "jkl", "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz"}
DIGIT = {letter: digit for digit, letters in KEYS.items() for letter in letters}


class DigitNode:
    def __init__(self) -> None:
        self.children: defaultdict[str, DigitNode] = defaultdict(DigitNode)
        self.names: set[str] = set()


class KeypadIndex:
    def __init__(self) -> None:
        self._root = DigitNode()
        self._calls: dict[str, int] = {}

    def add(self, name: str, calls: int = 0) -> None:
        self._calls[name] = calls
        for word in name.lower().split():
            node = self._root
            for char in word:
                if char in DIGIT:  # skip characters that aren't on the keypad
                    node = node.children[DIGIT[char]]
            node.names.add(name)

    def call(self, name: str) -> None:
        self._calls[name] += 1

    def search(self, digits: str, limit: int = 10) -> list[str]:
        if not digits:
            return self._best(set(self._calls), limit)
        node = self._root
        for digit in digits:
            if digit not in node.children:  # `in` doesn't create an entry
                return []
            node = node.children[digit]
        found, stack = set(), [node]
        while stack:
            node = stack.pop()
            found |= node.names
            stack.extend(node.children.values())
        return self._best(found, limit)

    def _best(self, names: set[str], limit: int) -> list[str]:
        return sorted(names, key=lambda name: (-self._calls[name], name))[:limit]


def main() -> None:
    print("Exercise 1: ids and matching indexes")
    book = PhoneBook()
    first, second = book.add("Asha", ["98000 00001"]), book.add("Asha", ["9800000002"])
    book.rename(first, "Asha Rao")
    assert book.who_is("9800000001") == "Asha Rao" and book.who_is("+91 98000 00002") == "Asha"
    book.delete(second)
    assert book.who_is("9800000002") is None
    print("  two people called Asha, renamed and deleted correctly")

    print("\nExercise 2: import")
    result = import_contacts([
        "Asha  Rao, 98000 00001", "asha rao,+91-98000-00002", "ASHA RAO,9800000001",
        "Ravi 9800000003", "Mira,12345", " ,9800000004",
    ])
    for name, numbers in result.contacts.items():
        print(f"  {name.display}: {[number.digits for number in numbers]}")
    for error in result.errors:
        print(f"  {error}")
    assert len(result.contacts) == 1 and len(result.errors) == 3

    print("\nExercise 3: number keys")
    keypad = KeypadIndex()
    for name, calls in (("Asha", 1), ("Ravi Ashok", 5), ("Crib", 0), ("Mira", 9)):
        keypad.add(name, calls)
    assert keypad.search("274") == ["Ravi Ashok", "Asha", "Crib"]
    assert keypad.search("2742") == ["Asha", "Crib"] and keypad.search("27465") == ["Ravi Ashok"]
    for _ in range(5):
        keypad.call("Asha")
    print(f"  '274': {keypad.search('274')}, '': {keypad.search('', limit=2)}, '1': {keypad.search('1')}")
    assert keypad.search("274")[0] == "Asha"


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. Which data structures?
   A dict from id to contact for the data, a dict from number to id for
   caller ID, and a trie from name words to ids for prefix search. Each
   search question has its own index.

2. Why not the name as key?
   Names aren't unique and they change. An id never changes, so everything
   else can refer to it safely.

3. How do you keep indexes consistent?
   Only two private methods touch them: one adds a contact everywhere, the
   other removes it everywhere. An update is remove, then add. Contacts are
   immutable, so nobody can change one behind the index's back.

4. When not a trie?
   For a few thousand contacts, where a scan takes a millisecond, or when the
   data lives in a database that has its own prefix index. The trie costs
   memory and code.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

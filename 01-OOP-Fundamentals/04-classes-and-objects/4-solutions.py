"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

import random
from collections.abc import Iterator
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. self.count += 1 reads the class value and writes an INSTANCE attribute,
#      so Product.count stays 0. It must be Product.count += 1.
#   2. reviews = [] is shared by every product.
#   3. Equality includes the price, but the rule says the same sku is the same
#      product.
#   4. The hash uses price, which can change. After a change, a set can no
#      longer find the product.
#   5. __eq__ crashes on other types, such as None. Return NotImplemented.
# ---------------------------------------------------------------------------
class Product:
    count = 0

    def __init__(self, sku: str, name: str, price: int) -> None:
        self._sku = sku  # identity, so no setter
        self.name = name
        self.price = price
        self.reviews: list[str] = []
        Product.count += 1

    @property
    def sku(self) -> str:
        return self._sku

    def add_review(self, text: str) -> None:
        self.reviews.append(text)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Product):
            return NotImplemented
        return self._sku == other._sku

    def __hash__(self) -> int:
        return hash(self._sku)


# ---------------------------------------------------------------------------
# Exercise 2: Account and Entry
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Entry:
    amount: int
    note: str

    def __post_init__(self) -> None:
        if self.amount == 0:
            raise ValueError("amount cannot be zero")


class Account:
    def __init__(self, owner: str) -> None:
        self.owner = owner
        self._entries: list[Entry] = []

    @property
    def entries(self) -> tuple[Entry, ...]:
        return tuple(self._entries)

    @property
    def balance(self) -> int:
        return sum(e.amount for e in self._entries)

    def add_entry(self, amount: int, note: str) -> None:
        self._entries.append(Entry(amount, note))

    def largest_expense(self) -> Entry | None:
        expenses = (e for e in self._entries if e.amount < 0)
        return min(expenses, key=lambda e: e.amount, default=None)


# ---------------------------------------------------------------------------
# Exercise 3: Card and Deck
# ---------------------------------------------------------------------------
RANKS = ("A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K")
SUITS = ("Spades", "Hearts", "Diamonds", "Clubs")


@dataclass(frozen=True)
class Card:
    rank: str
    suit: str

    def __post_init__(self) -> None:
        if self.rank not in RANKS or self.suit not in SUITS:
            raise ValueError(f"invalid card: {self.rank} of {self.suit}")

    def __str__(self) -> str:
        return f"{self.rank} of {self.suit}"


class Deck:
    def __init__(self, cards: list[Card]) -> None:
        self._cards = list(cards)

    @classmethod
    def standard(cls) -> "Deck":
        return cls([Card(rank, suit) for suit in SUITS for rank in RANKS])

    def __len__(self) -> int:
        return len(self._cards)

    def __iter__(self) -> Iterator[Card]:
        return iter(tuple(self._cards))

    def shuffle(self, rng: random.Random) -> None:
        rng.shuffle(self._cards)

    def deal(self, n: int) -> list[Card]:
        if not 0 <= n <= len(self._cards):
            raise ValueError(f"cannot deal {n} from {len(self._cards)} cards")
        dealt, self._cards = self._cards[:n], self._cards[n:]
        return dealt


def main() -> None:
    print("Exercise 1: identity by sku")
    pen, other_pen = Product("P1", "Pen", 10), Product("P1", "Pen", 12)
    catalogue = {pen}
    pen.price = 99
    pen.add_review("nice")
    assert pen in catalogue and pen == other_pen and pen != None  # noqa: E711
    assert Product.count == 2 and other_pen.reviews == []
    print("  still found after a price change")

    print("\nExercise 2: account with entries")
    account = Account("Asha")
    account.add_entry(1000, "salary")
    account.add_entry(-300, "rent")
    account.add_entry(-50, "tea")
    assert account.balance == 650
    print(f"  balance={account.balance}, largest={account.largest_expense()}")
    assert Account("new").largest_expense() is None

    print("\nExercise 3: deck of cards")
    deck = Deck.standard()
    assert len(set(deck)) == 52
    deck.shuffle(random.Random(7))
    print(f"  dealt: {[str(c) for c in deck.deal(3)]}, {len(deck)} left")
    try:
        deck.deal(100)
    except ValueError as error:
        print(f"  deal(100): blocked ({error})")
    assert len(deck) == 49


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. Class attribute vs instance attribute?
   A class attribute is stored once on the class and seen by every object;
   good for constants. An instance attribute is set on self and belongs to one
   object. The trap is a mutable class attribute, such as a list, which every
   object then changes together.

2. Why must __eq__ and __hash__ agree?
   Sets and dicts use the hash to pick a bucket, then equality to confirm. If
   two equal objects have different hashes, the lookup goes to the wrong
   bucket and misses. So hash the same fields you compare, and only fields
   that never change.

3. Dataclass, Pydantic model or plain class?
   Pydantic at the edges, where data is untrusted and needs parsing. A
   dataclass for plain data inside the domain. A plain class when the object
   has rules about how its state changes.

4. Entity vs value object?
   An entity has an identity that lasts while its details change, like a
   Member with an id. A value object is defined by its values, like Money or
   a date range, so it should be immutable and compared by value.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

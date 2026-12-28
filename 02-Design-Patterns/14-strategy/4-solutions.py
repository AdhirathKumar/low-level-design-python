"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. The cost() signatures differ, so strategies aren't interchangeable.
#   2. Order checks the strategy's type, so each new strategy edits Order.
#   3. FreeOverTotal remembers totals between calls: a second order of 600
#      gets free delivery because of the first.
#   Fix: pass everything a strategy might need in one object, and put
#   settings such as the rate in the strategy's constructor.
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Parcel:
    weight: int
    price: int


class DeliveryStrategy(ABC):
    @abstractmethod
    def cost(self, parcel: Parcel) -> int: ...


class FlatRate(DeliveryStrategy):
    def cost(self, parcel: Parcel) -> int:
        return 50


class ByWeight(DeliveryStrategy):
    def __init__(self, rate: int) -> None:
        self._rate = rate

    def cost(self, parcel: Parcel) -> int:
        return parcel.weight * self._rate


class FreeOver(DeliveryStrategy):
    def __init__(self, limit: int, otherwise: DeliveryStrategy) -> None:
        self._limit = limit
        self._otherwise = otherwise

    def cost(self, parcel: Parcel) -> int:
        return 0 if parcel.price > self._limit else self._otherwise.cost(parcel)


class Order:
    def __init__(self, weight: int, price: int, delivery: DeliveryStrategy) -> None:
        self._parcel = Parcel(weight, price)
        self._delivery = delivery

    def delivery_cost(self) -> int:
        return self._delivery.cost(self._parcel)


# ---------------------------------------------------------------------------
# Exercise 2: modes are functions
# ---------------------------------------------------------------------------
Movies = list[dict]
Mode = Callable[[Movies], Movies]


def by_rating(movies: Movies) -> Movies:
    return sorted(movies, key=lambda m: -m["rating"])


def newest(movies: Movies) -> Movies:
    return sorted(movies, key=lambda m: -m["year"])


def few_votes(movies: Movies) -> Movies:
    return [m for m in movies if m["votes"] < 1000]


def combine(*modes: Mode) -> Mode:
    def combined(movies: Movies) -> Movies:
        for mode in modes:
            movies = mode(movies)
        return movies
    return combined


MODES: dict[str, Mode] = {
    "rating": by_rating,
    "newest": newest,
    "hidden_gems": combine(few_votes, by_rating),
    "newest_hidden_gems": combine(few_votes, newest),
}


def top_movies(movies: Movies, mode: str, limit: int) -> Movies:
    if mode not in MODES:
        raise ValueError(f"unknown mode {mode!r}, choose from {sorted(MODES)}")
    return MODES[mode](movies)[:limit]


# ---------------------------------------------------------------------------
# Exercise 3: password rules. Rule classes are callable, so plain functions
# fit the same type.
# ---------------------------------------------------------------------------
Check = Callable[[str], str | None]


class Rule(ABC):
    @abstractmethod
    def check(self, password: str) -> str | None: ...

    def __call__(self, password: str) -> str | None:
        return self.check(password)


class MinLength(Rule):
    def __init__(self, length: int) -> None:
        self._length = length

    def check(self, password: str) -> str | None:
        return None if len(password) >= self._length else f"use at least {self._length} characters"


class HasDigit(Rule):
    def check(self, password: str) -> str | None:
        return None if any(c.isdigit() for c in password) else "add a digit"


class NotIn(Rule):
    def __init__(self, words: list[str]) -> None:
        self._words = {word.lower() for word in words}

    def check(self, password: str) -> str | None:
        return "too common" if password.lower() in self._words else None


class PasswordPolicy:
    def __init__(self, rules: list[Check]) -> None:
        self._rules = list(rules)

    def errors(self, password: str) -> list[str]:
        return [message for rule in self._rules if (message := rule(password)) is not None]


def no_spaces(password: str) -> str | None:
    return "remove the spaces" if " " in password else None


POLICIES = {
    "basic": PasswordPolicy([MinLength(6), NotIn(["password", "qwerty"])]),
    "admin": PasswordPolicy([MinLength(12), HasDigit(), no_spaces]),
}


def main() -> None:
    print("Exercise 1: interchangeable and stateless")
    free_over = FreeOver(1000, otherwise=FlatRate())
    assert [Order(1, 600, free_over).delivery_cost() for _ in range(2)] == [50, 50]
    assert Order(3, 100, ByWeight(10)).delivery_cost() == 30
    print(f"  order of 1200: {Order(1, 1200, free_over).delivery_cost()}")

    print("\nExercise 2: modes")
    movies = [
        {"name": "A", "rating": 9, "year": 2001, "votes": 5000},
        {"name": "B", "rating": 7, "year": 2020, "votes": 200},
        {"name": "C", "rating": 8, "year": 2010, "votes": 300},
    ]
    for mode in MODES:
        print(f"  {mode:<19} {[m['name'] for m in top_movies(movies, mode, 2)]}")

    print("\nExercise 3: password policies")
    print(f"  basic: {POLICIES['basic'].errors('QWERTY')}")
    print(f"  admin: {POLICIES['admin'].errors('my pass')}")
    assert POLICIES["admin"].errors("longenough123") == []


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. What problem does Strategy solve?
   An algorithm that has several versions, or will get more. Each version
   becomes its own class behind an interface, so adding one doesn't edit the
   code that uses it, and each can be tested alone.

2. When is a function better?
   When the strategy is one stateless operation. Python functions can be
   stored and passed around, so a class adds nothing. I use a class when it
   needs settings, state or more than one method.

3. Strategy vs State?
   The structure is the same. A strategy is chosen from outside and doesn't
   know the others. A state changes from inside as events happen, and states
   decide which comes next.

4. Where does the if/elif go?
   To one place at the edge, usually a dictionary from a name or enum to a
   strategy. The rest of the code works with the interface, so a new option
   changes only that dictionary.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

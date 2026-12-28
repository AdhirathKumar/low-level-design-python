"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

import json
from abc import ABC, abstractmethod
from collections.abc import Callable


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. The registry stores instances, so every booking shares one bike and
#      one car. The second bike booking fails.
#   2. .get() returns None for an unknown kind. The error appears later as
#      "'NoneType' object has no attribute 'passengers'".
#   3. book() checks for Bike and ignores the seat limit of every other type:
#      a car accepts any number of passengers. Each vehicle should enforce
#      its own seats.
# ---------------------------------------------------------------------------
class Vehicle(ABC):
    seats: int

    def __init__(self) -> None:
        self._passengers: list[str] = []

    @property
    def passengers(self) -> tuple[str, ...]:
        return tuple(self._passengers)

    def board(self, passenger: str) -> None:
        if len(self._passengers) == self.seats:
            raise ValueError(f"{type(self).__name__.lower()} is full")
        self._passengers.append(passenger)


class Car(Vehicle):
    seats = 4


class Bike(Vehicle):
    seats = 1


class VehicleFactory:
    _types: dict[str, type[Vehicle]] = {"car": Car, "bike": Bike}

    def create(self, kind: str) -> Vehicle:
        if kind not in self._types:
            raise ValueError(f"unknown vehicle: {kind}")
        return self._types[kind]()


def book(kind: str, passenger: str) -> Vehicle:
    vehicle = VehicleFactory().create(kind)
    vehicle.board(passenger)
    return vehicle


# ---------------------------------------------------------------------------
# Exercise 2: parsers that register themselves
# ---------------------------------------------------------------------------
class ConfigParser(ABC):
    @abstractmethod
    def parse(self, text: str) -> dict: ...


PARSERS: dict[str, type[ConfigParser]] = {}


def register(extension: str) -> Callable[[type[ConfigParser]], type[ConfigParser]]:
    def decorator(cls: type[ConfigParser]) -> type[ConfigParser]:
        PARSERS[extension] = cls
        return cls
    return decorator


@register(".json")
class JsonParser(ConfigParser):
    def parse(self, text: str) -> dict:
        return json.loads(text)


@register(".env")
class EnvParser(ConfigParser):
    def parse(self, text: str) -> dict:
        return dict(line.split("=", 1) for line in text.splitlines() if line)


@register(".ini")
class IniParser(ConfigParser):
    def parse(self, text: str) -> dict:
        lines = (line for line in text.splitlines() if line and not line.startswith("["))
        return {key.strip(): value.strip() for key, value in (line.split("=", 1) for line in lines)}


def parser_for(path: str) -> ConfigParser:
    for extension, parser in PARSERS.items():
        if path.endswith(extension):
            return parser()
    raise ValueError(f"no parser for {path}")


def load_config(path: str, text: str) -> dict:
    return parser_for(path).parse(text)


def validate_config(path: str, text: str) -> bool:
    return "port" in load_config(path, text)


# ---------------------------------------------------------------------------
# Exercise 3: levels decide which enemies to create
# ---------------------------------------------------------------------------
class Enemy:
    name = "enemy"
    hp = 0


class Goblin(Enemy):
    name, hp = "goblin", 30


class Orc(Enemy):
    name, hp = "orc", 80


class Dragon(Enemy):
    name, hp = "dragon", 300


class Level(ABC):
    def start(self, count: int) -> list[Enemy]:
        return [self.create_enemy(index) for index in range(count)]

    @abstractmethod
    def create_enemy(self, index: int) -> Enemy: ...


class ForestLevel(Level):
    def create_enemy(self, index: int) -> Enemy:
        return Goblin()


class CaveLevel(Level):
    def create_enemy(self, index: int) -> Enemy:
        return Goblin() if (index + 1) % 3 == 0 else Orc()


class BossLevel(Level):
    def create_enemy(self, index: int) -> Enemy:
        return Dragon() if index == 0 else Orc()


def main() -> None:
    print("Exercise 1: a new vehicle per booking")
    first, second = book("bike", "asha"), book("bike", "ravi")
    assert first is not second and second.passengers == ("ravi",)
    try:
        book("truck", "mira")
    except ValueError as error:
        print(f"  {error}")

    print("\nExercise 2: one place chooses the parser")
    assert load_config("a.json", '{"port": 1}') == {"port": 1}
    assert load_config("a.env", "port=1\nhost=x=y") == {"port": "1", "host": "x=y"}
    assert validate_config("a.ini", "[web]\nport = 80")
    print(f"  registered: {list(PARSERS)}")

    print("\nExercise 3: levels")
    for level in (ForestLevel(), CaveLevel(), BossLevel()):
        print(f"  {type(level).__name__}: {[enemy.name for enemy in level.start(4)]}")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. What problem does a factory solve?
   It separates choosing and creating an object from using it. Without it,
   every caller repeats the same if/elif over concrete classes, and each new
   type means editing all of them.

2. Simple factory vs Factory Method?
   A simple factory is one function or class that picks from known types.
   Factory Method puts a creation step inside a parent's workflow and lets
   each subclass override that step.

3. How does it support open/closed?
   Callers depend on the interface, so a new type is a new class plus one
   registration. The code that uses the objects isn't edited.

4. When is it unnecessary?
   When there's one class and no decision to make. A factory that only calls
   a constructor adds a step without hiding anything.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. LightFactory.input() returns DarkInput: the family is mixed inside the
#      factory itself.
#   2. LightInput has render() instead of draw(). Bug 1 hides this: fix the
#      factory and the screen crashes. An ABC would catch it.
#   3. add_help() creates a DarkButton directly, bypassing the factory. The
#      screen must keep the factory and use it.
# ---------------------------------------------------------------------------
class Widget(ABC):
    @abstractmethod
    def draw(self) -> str: ...


class DarkButton(Widget):
    def draw(self) -> str:
        return "dark button"


class DarkInput(Widget):
    def draw(self) -> str:
        return "dark input"


class LightButton(Widget):
    def draw(self) -> str:
        return "light button"


class LightInput(Widget):
    def draw(self) -> str:
        return "light input"


class WidgetFactory(ABC):
    @abstractmethod
    def button(self) -> Widget: ...

    @abstractmethod
    def input(self) -> Widget: ...


class DarkFactory(WidgetFactory):
    def button(self) -> Widget:
        return DarkButton()

    def input(self) -> Widget:
        return DarkInput()


class LightFactory(WidgetFactory):
    def button(self) -> Widget:
        return LightButton()

    def input(self) -> Widget:
        return LightInput()


class LoginScreen:
    def __init__(self, factory: WidgetFactory) -> None:
        self._factory = factory
        self._widgets = [factory.input(), factory.button()]

    def add_help(self) -> None:
        self._widgets.append(self._factory.button())

    def draw(self) -> list[str]:
        return [widget.draw() for widget in self._widgets]


# ---------------------------------------------------------------------------
# Exercise 2: one family per region
# ---------------------------------------------------------------------------
class TaxRule(ABC):
    @abstractmethod
    def tax(self, amount: int) -> int: ...


class PercentTax(TaxRule):
    def __init__(self, percent: int) -> None:
        self._percent = percent

    def tax(self, amount: int) -> int:
        return amount * self._percent // 100


class MoneyFormat:
    def __init__(self, code: str) -> None:
        self._code = code

    def format(self, amount: int) -> str:
        return f"{self._code} {amount}"


class RegionFactory(ABC):
    @abstractmethod
    def tax_rule(self) -> TaxRule: ...

    @abstractmethod
    def money_format(self) -> MoneyFormat: ...


class India(RegionFactory):
    def tax_rule(self) -> TaxRule:
        return PercentTax(18)

    def money_format(self) -> MoneyFormat:
        return MoneyFormat("INR")


class UnitedKingdom(RegionFactory):
    def tax_rule(self) -> TaxRule:
        return PercentTax(20)

    def money_format(self) -> MoneyFormat:
        return MoneyFormat("GBP")


class UnitedStates(RegionFactory):  # added without editing the others
    def tax_rule(self) -> TaxRule:
        return PercentTax(0)

    def money_format(self) -> MoneyFormat:
        return MoneyFormat("USD")


REGIONS: dict[str, RegionFactory] = {"IN": India(), "UK": UnitedKingdom(), "US": UnitedStates()}


def invoice(region: str, amount: int) -> str:
    if region not in REGIONS:
        raise ValueError(f"unsupported region: {region}")
    factory = REGIONS[region]
    money = factory.money_format()
    return f"{money.format(amount)} + tax {money.format(factory.tax_rule().tax(amount))}"


# ---------------------------------------------------------------------------
# Exercise 3: game worlds
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Hero:
    name: str


@dataclass(frozen=True)
class Enemy:
    name: str


@dataclass(frozen=True)
class Weapon:
    name: str
    damage: int


class WorldFactory(ABC):
    @abstractmethod
    def create_hero(self) -> Hero: ...

    @abstractmethod
    def create_enemy(self) -> Enemy: ...

    @abstractmethod
    def create_weapon(self) -> Weapon: ...


class MedievalFactory(WorldFactory):
    def create_hero(self) -> Hero:
        return Hero("Knight")

    def create_enemy(self) -> Enemy:
        return Enemy("Dragon")

    def create_weapon(self) -> Weapon:
        return Weapon("Sword", 12)


class SpaceFactory(WorldFactory):
    def create_hero(self) -> Hero:
        return Hero("Pilot")

    def create_enemy(self) -> Enemy:
        return Enemy("Alien")

    def create_weapon(self) -> Weapon:
        return Weapon("Laser", 20)


@dataclass(frozen=True)
class DataWorld(WorldFactory):
    """A family defined by values. Good when creation needs no logic."""

    hero: str
    enemy: str
    weapon: str
    damage: int

    def create_hero(self) -> Hero:
        return Hero(self.hero)

    def create_enemy(self) -> Enemy:
        return Enemy(self.enemy)

    def create_weapon(self) -> Weapon:
        return Weapon(self.weapon, self.damage)


class Game:
    def __init__(self, factory: WorldFactory) -> None:
        self._hero = factory.create_hero()
        self._enemy = factory.create_enemy()
        self._weapon = factory.create_weapon()

    def fight(self) -> str:
        weapon = self._weapon
        return f"{self._hero.name} hits {self._enemy.name} with {weapon.name} for {weapon.damage}"


def main() -> None:
    print("Exercise 1: a light screen is all light")
    screen = LoginScreen(LightFactory())
    screen.add_help()
    assert all(text.startswith("light") for text in screen.draw())
    print(f"  {screen.draw()}")

    print("\nExercise 2: invoices by region")
    for region in ("IN", "UK", "US", "XX"):
        try:
            print(f"  {invoice(region, 1000)}")
        except ValueError as error:
            print(f"  {error}")

    print("\nExercise 3: worlds")
    western = DataWorld("Sheriff", "Bandit", "Lasso", 8)
    for factory in (MedievalFactory(), SpaceFactory(), western):
        print(f"  {Game(factory).fight()}")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. Abstract Factory vs Factory Method?
   Factory Method is one overridable method that creates one product.
   Abstract Factory is an object with several creation methods whose products
   are designed to work together. It's often built out of factory methods.

2. What does it protect you from?
   Mixing parts from different families, such as a dark input on a light
   screen. The family is chosen once, and every part comes from it.

3. What change is painful?
   A new kind of product. Adding a tooltip means a new method on the factory
   interface and on every concrete factory. Adding a new family is easy.

4. Less code in Python?
   A frozen dataclass whose fields are the classes or values of the family,
   with one constant per family. If creation needs logic, I'd go back to
   factory classes.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

"""SOLID Principles in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class Order:
    item: str
    total: int


# O: a new discount is a new class.
class Discount(ABC):
    @abstractmethod
    def apply(self, total: int) -> int: ...


class NoDiscount(Discount):
    def apply(self, total: int) -> int:
        return total


class PercentOff(Discount):
    def __init__(self, percent: int) -> None:
        self._percent = percent

    def apply(self, total: int) -> int:
        return total * (100 - self._percent) // 100


# I: two small interfaces instead of one big one.
class OrderRepository(ABC):
    @abstractmethod
    def save(self, order: Order) -> None: ...


class Notifier(ABC):
    @abstractmethod
    def order_placed(self, order: Order) -> None: ...


class MemoryRepository(OrderRepository):
    def __init__(self) -> None:
        self.saved: list[Order] = []

    def save(self, order: Order) -> None:
        self.saved.append(order)


class ConsoleNotifier(Notifier):
    def order_placed(self, order: Order) -> None:
        print(f"  [email] thanks for ordering {order.item}, total {order.total}")


# S: this class only knows the steps. D: it receives everything it needs.
class OrderService:
    def __init__(self, discount: Discount, repository: OrderRepository, notifier: Notifier) -> None:
        self._discount = discount
        self._repository = repository
        self._notifier = notifier

    def place(self, order: Order) -> None:
        order.total = self._discount.apply(order.total)
        self._repository.save(order)
        self._notifier.order_placed(order)


# L: only birds that can fly promise fly().
class Bird:
    def eat(self) -> str:
        return "eating"


class FlyingBird(Bird):
    def fly(self) -> str:
        return "flying"


class Sparrow(FlyingBird):
    pass


class Penguin(Bird):
    pass


def main() -> None:
    print("S, O, I, D: swap any part without editing OrderService")
    repository = MemoryRepository()
    for discount in (NoDiscount(), PercentOff(10)):
        OrderService(discount, repository, ConsoleNotifier()).place(Order("book", 500))
    print(f"  saved totals: {[order.total for order in repository.saved]}")

    print("\nL: every child keeps its parent's promises")
    birds: list[Bird] = [Sparrow(), Penguin()]
    print(f"  all eat: {[bird.eat() for bird in birds]}")
    flyers: list[FlyingBird] = [Sparrow()]
    print(f"  flyers fly: {[bird.fly() for bird in flyers]}")


if __name__ == "__main__":
    main()

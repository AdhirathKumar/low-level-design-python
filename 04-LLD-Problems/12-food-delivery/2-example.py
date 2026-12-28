"""Food Delivery (Swiggy) in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

import itertools
import math
from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum


class OrderError(Exception):
    pass


class Role(Enum):
    CUSTOMER = "customer"
    RESTAURANT = "restaurant"
    PARTNER = "partner"


class Status(Enum):
    PLACED = "placed"
    ACCEPTED = "accepted"
    READY = "ready"
    PICKED_UP = "picked up"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


# Which step is allowed, and who may take it.
TRANSITIONS: dict[tuple[Status, Status], set[Role]] = {
    (Status.PLACED, Status.ACCEPTED): {Role.RESTAURANT},
    (Status.PLACED, Status.CANCELLED): {Role.CUSTOMER, Role.RESTAURANT},
    (Status.ACCEPTED, Status.READY): {Role.RESTAURANT},
    (Status.READY, Status.PICKED_UP): {Role.PARTNER},
    (Status.PICKED_UP, Status.DELIVERED): {Role.PARTNER},
}

Point = tuple[float, float]


@dataclass
class MenuItem:
    name: str
    price: int
    available: bool = True


@dataclass(frozen=True)
class OrderLine:
    """A copy of the menu item at the moment of ordering."""

    name: str
    price: int
    quantity: int


@dataclass
class Partner:
    name: str
    location: Point
    busy: bool = False


class Restaurant:
    def __init__(self, name: str, location: Point, menu: list[MenuItem]) -> None:
        self.name = name
        self.location = location
        self.menu = {item.name: item for item in menu}

    def line(self, name: str, quantity: int) -> OrderLine:
        item = self.menu.get(name)
        if item is None or not item.available:
            raise OrderError(f"{name} is not available")
        if quantity <= 0:
            raise OrderError("quantity must be positive")
        return OrderLine(item.name, item.price, quantity)


class Order:
    def __init__(self, order_id: int, customer: str, restaurant: Restaurant, lines: list[OrderLine]) -> None:
        if not lines:
            raise OrderError("the order is empty")
        self.order_id = order_id
        self.customer = customer
        self.restaurant = restaurant
        self.lines = tuple(lines)
        self.partner: Partner | None = None
        self._status = Status.PLACED

    @property
    def status(self) -> Status:
        return self._status

    @property
    def total(self) -> int:
        return sum(line.price * line.quantity for line in self.lines)

    def move_to(self, status: Status, role: Role) -> None:
        roles = TRANSITIONS.get((self._status, status))
        if roles is None:
            raise OrderError(f"can't go from {self._status.value} to {status.value}")
        if role not in roles:
            raise OrderError(f"a {role.value} can't do this")
        self._status = status


class AssignmentStrategy(ABC):
    @abstractmethod
    def choose(self, partners: list[Partner], restaurant: Restaurant) -> Partner: ...


class Nearest(AssignmentStrategy):
    def choose(self, partners: list[Partner], restaurant: Restaurant) -> Partner:
        return min(partners, key=lambda p: math.dist(p.location, restaurant.location))


Listener = Callable[[Order], None]


class OrderService:
    def __init__(self, partners: list[Partner], assignment: AssignmentStrategy) -> None:
        self._partners = partners
        self._assignment = assignment
        self._listeners: dict[Status, list[Listener]] = {status: [] for status in Status}
        self._waiting: list[Order] = []  # ready, but no partner yet
        self._ids = itertools.count(1)

    def on(self, status: Status, listener: Listener) -> None:
        self._listeners[status].append(listener)

    def place(self, customer: str, restaurant: Restaurant, items: dict[str, int]) -> Order:
        lines = [restaurant.line(name, quantity) for name, quantity in items.items()]
        order = Order(next(self._ids), customer, restaurant, lines)
        self._announce(order)
        return order

    def advance(self, order: Order, status: Status, role: Role) -> None:
        if status is Status.PICKED_UP and order.partner is None:
            raise OrderError("no partner assigned yet")
        order.move_to(status, role)
        self._announce(order)
        if status is Status.READY:
            self._waiting.append(order)
        if status is Status.DELIVERED:
            order.partner.busy = False
        self._assign_waiting()

    def _assign_waiting(self) -> None:
        while self._waiting:
            free = [partner for partner in self._partners if not partner.busy]
            if not free:
                return
            order = self._waiting.pop(0)
            order.partner = self._assignment.choose(free, order.restaurant)
            order.partner.busy = True

    def _announce(self, order: Order) -> None:
        for listener in self._listeners[order.status]:
            listener(order)


def main() -> None:
    kitchen = Restaurant("Spice Route", (0, 0), [MenuItem("dosa", 80), MenuItem("chai", 20)])
    service = OrderService([Partner("Dev", (5, 5)), Partner("Mira", (1, 1))], Nearest())
    service.on(Status.PLACED, lambda o: print(f"  [to restaurant] new order {o.order_id}"))
    service.on(Status.ACCEPTED, lambda o: print(f"  [to {o.customer}] being prepared"))
    service.on(Status.PICKED_UP, lambda o: print(f"  [to {o.customer}] {o.partner.name} is on the way"))

    print("Demo 1: from order to delivery")
    order = service.place("asha", kitchen, {"dosa": 2, "chai": 1})
    kitchen.menu["dosa"].price = 999  # changing the menu doesn't change the order
    for status, role in (
        (Status.ACCEPTED, Role.RESTAURANT), (Status.READY, Role.RESTAURANT),
        (Status.PICKED_UP, Role.PARTNER), (Status.DELIVERED, Role.PARTNER),
    ):
        service.advance(order, status, role)
    print(f"  {order.status.value}, total {order.total}")

    print("\nDemo 2: rules about steps and roles")
    second = service.place("ravi", kitchen, {"chai": 1})
    for status, role in (
        (Status.READY, Role.RESTAURANT), (Status.ACCEPTED, Role.CUSTOMER), (Status.CANCELLED, Role.CUSTOMER),
    ):
        try:
            service.advance(second, status, role)
            print(f"  {role.value} -> {status.value}: ok")
        except OrderError as error:
            print(f"  {role.value} -> {status.value}: refused ({error})")

    print("\nDemo 3: sold out")
    kitchen.menu["chai"].available = False
    try:
        service.place("asha", kitchen, {"chai": 1})
    except OrderError as error:
        print(f"  {error}")


if __name__ == "__main__":
    main()

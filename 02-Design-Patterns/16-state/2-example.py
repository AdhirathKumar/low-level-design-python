"""State in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

from enum import Enum


class InvalidAction(Exception):
    pass


# Demo 1 (Step 2): an enum and a transition table.
class Light(Enum):
    RED = "red"
    GREEN = "green"
    YELLOW = "yellow"


NEXT_LIGHT = {Light.RED: Light.GREEN, Light.GREEN: Light.YELLOW, Light.YELLOW: Light.RED}


# Demo 2 (Steps 3 and 4): one class per state.
class OrderState:
    def pay(self, order: "Order") -> None:
        self._refuse("pay")

    def ship(self, order: "Order") -> None:
        self._refuse("ship")

    def cancel(self, order: "Order") -> None:
        self._refuse("cancel")

    def _refuse(self, action: str) -> None:
        raise InvalidAction(f"can't {action} when {type(self).__name__}")


class Placed(OrderState):
    def pay(self, order: "Order") -> None:
        order._state = Paid()

    def cancel(self, order: "Order") -> None:
        order._state = Cancelled()


class Paid(OrderState):
    def ship(self, order: "Order") -> None:
        order._state = Shipped()

    def cancel(self, order: "Order") -> None:
        order.refunds += 1
        order._state = Cancelled()


class Shipped(OrderState):
    pass


class Cancelled(OrderState):
    pass


class Order:
    def __init__(self) -> None:
        self._state: OrderState = Placed()  # changed only by the state classes
        self.refunds = 0

    @property
    def status(self) -> str:
        return type(self._state).__name__

    def pay(self) -> None:
        self._state.pay(self)

    def ship(self) -> None:
        self._state.ship(self)

    def cancel(self) -> None:
        self._state.cancel(self)


def main() -> None:
    print("Demo 1: a traffic light from a table")
    light, seen = Light.RED, []
    for _ in range(4):
        seen.append(light.value)
        light = NEXT_LIGHT[light]
    print(f"  {seen}")

    print("\nDemo 2: cancel() behaves differently in each state")
    unpaid, paid = Order(), Order()
    unpaid.cancel()
    paid.pay()
    paid.cancel()
    print(f"  unpaid: {unpaid.status}, refunds={unpaid.refunds}")
    print(f"  paid:   {paid.status}, refunds={paid.refunds}")

    shipped = Order()
    shipped.pay()
    shipped.ship()
    try:
        shipped.cancel()
    except InvalidAction as error:
        print(f"  {error}")


if __name__ == "__main__":
    main()

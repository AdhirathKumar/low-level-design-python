"""Abstraction in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

from abc import ABC, abstractmethod
from typing import Protocol


# Demo 1 (Steps 1 and 2): an interface and two implementations.
class PaymentGateway(ABC):
    @abstractmethod
    def charge(self, amount: int) -> str:
        """Charge the amount in rupees and return a payment id."""


class StripeGateway(PaymentGateway):
    def charge(self, amount: int) -> str:
        return f"stripe-{amount * 100}"  # Stripe counts in paise: hidden here


class RazorpayGateway(PaymentGateway):
    def charge(self, amount: int) -> str:
        return f"razorpay-{amount}"


class ForgetfulGateway(PaymentGateway):
    """Forgot to implement charge()."""


# Demo 2 (Step 3): the caller only knows the interface.
class Checkout:
    def __init__(self, gateway: PaymentGateway) -> None:
        self._gateway = gateway

    def pay(self, amount: int) -> str:
        return self._gateway.charge(amount)


# Demo 3 (Going deeper): a Protocol needs no inheritance.
class Notifier(Protocol):
    def send(self, message: str) -> None: ...


class ConsoleNotifier:
    def send(self, message: str) -> None:
        print(f"  [console] {message}")


def alert(notifier: Notifier, message: str) -> None:
    notifier.send(message)


def main() -> None:
    print("Demo 1: incomplete classes can't be created")
    for cls in (PaymentGateway, ForgetfulGateway):
        try:
            cls()
        except TypeError as error:
            print(f"  {cls.__name__}(): blocked ({error})")

    print("\nDemo 2: same Checkout, different gateways")
    for gateway in (StripeGateway(), RazorpayGateway()):
        print(f"  {Checkout(gateway).pay(500)}")

    print("\nDemo 3: ConsoleNotifier fits the Protocol by shape alone")
    alert(ConsoleNotifier(), "disk almost full")


if __name__ == "__main__":
    main()

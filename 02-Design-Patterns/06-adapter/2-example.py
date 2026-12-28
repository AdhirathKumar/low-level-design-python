"""Adapter in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

from abc import ABC, abstractmethod


# Two "third-party" libraries we can't change.
class StripeError(Exception):
    pass


class StripeClient:
    def create_charge(self, amount_cents: int, currency: str) -> dict[str, str]:
        if amount_cents > 1_000_000:
            raise StripeError("amount_too_large")
        return {"id": f"ch_{amount_cents}_{currency}"}


class RazorpayPayment:
    def __init__(self, payment_id: str) -> None:
        self.payment_id = payment_id


class RazorpayClient:
    def make_payment(self, options: dict[str, int]) -> RazorpayPayment:
        return RazorpayPayment(f"pay_{options['amount']}")


# Step 1: the interface our code wants.
class PaymentFailed(Exception):
    pass


class PaymentGateway(ABC):
    @abstractmethod
    def pay(self, rupees: int) -> str: ...


# Steps 2 and 3: adapters translate names, units, results and errors.
class StripeAdapter(PaymentGateway):
    def __init__(self, client: StripeClient) -> None:
        self._client = client

    def pay(self, rupees: int) -> str:
        try:
            result = self._client.create_charge(rupees * 100, "inr")
        except StripeError as error:
            raise PaymentFailed(str(error)) from error
        return result["id"]


class RazorpayAdapter(PaymentGateway):
    def __init__(self, client: RazorpayClient) -> None:
        self._client = client

    def pay(self, rupees: int) -> str:
        return self._client.make_payment({"amount": rupees * 100}).payment_id


def checkout(gateway: PaymentGateway, rupees: int) -> str:
    try:
        return f"paid: {gateway.pay(rupees)}"
    except PaymentFailed as error:
        return f"failed: {error}"


def main() -> None:
    print("Demo 1: one checkout, two libraries")
    for gateway in (StripeAdapter(StripeClient()), RazorpayAdapter(RazorpayClient())):
        print(f"  {checkout(gateway, 500)}")

    print("\nDemo 2: the caller only knows PaymentFailed")
    print(f"  {checkout(StripeAdapter(StripeClient()), 50_000)}")


if __name__ == "__main__":
    main()

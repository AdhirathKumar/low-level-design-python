"""Facade in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

class OutOfStock(Exception):
    pass


class PaymentFailed(Exception):
    pass


# Four small subsystems. Each knows its own job and nothing else.
class Inventory:
    def __init__(self, stock: dict[str, int]) -> None:
        self.stock = stock

    def reserve(self, sku: str, quantity: int) -> None:
        if self.stock.get(sku, 0) < quantity:
            raise OutOfStock(sku)
        self.stock[sku] -= quantity

    def release(self, sku: str, quantity: int) -> None:
        self.stock[sku] += quantity


class Payments:
    def charge(self, user: str, amount: int) -> str:
        if amount > 10_000:
            raise PaymentFailed("card limit exceeded")
        return f"pay-{user}-{amount}"


class Shipping:
    def create_label(self, address: str) -> str:
        return f"track-{address}"


class Emails:
    def confirm(self, user: str, tracking: str) -> None:
        print(f"  [email to {user}] on its way: {tracking}")


# The facade knows the order of the steps and how to undo them.
class OrderFacade:
    def __init__(self, inventory: Inventory, payments: Payments, shipping: Shipping, emails: Emails) -> None:
        self._inventory = inventory
        self._payments = payments
        self._shipping = shipping
        self._emails = emails

    def place(self, user: str, sku: str, quantity: int, amount: int, address: str) -> str:
        self._inventory.reserve(sku, quantity)
        try:
            payment_id = self._payments.charge(user, amount)
        except PaymentFailed:
            self._inventory.release(sku, quantity)
            raise
        self._emails.confirm(user, self._shipping.create_label(address))
        return payment_id


def main() -> None:
    inventory = Inventory({"book": 2})
    orders = OrderFacade(inventory, Payments(), Shipping(), Emails())

    print("Demo 1: one call hides four subsystems")
    print(f"  {orders.place('asha', 'book', 1, 500, 'Pune')}")
    print(f"  stock left: {inventory.stock}")

    print("\nDemo 2: a failed payment gives the stock back")
    try:
        orders.place("ravi", "book", 1, 99_999, "Delhi")
    except PaymentFailed as error:
        print(f"  payment failed: {error}")
    print(f"  stock left: {inventory.stock}")


if __name__ == "__main__":
    main()

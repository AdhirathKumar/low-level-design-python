"""E-commerce Cart in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass


class CartError(Exception):
    pass


@dataclass(frozen=True)
class Product:
    product_id: str
    name: str
    price: int  # paise


@dataclass(frozen=True)
class Line:
    product: Product
    quantity: int

    @property
    def total(self) -> int:
        return self.product.price * self.quantity


class Cart:
    """What the customer wants. No prices: those are looked up when needed."""

    def __init__(self) -> None:
        self._quantities: dict[str, int] = {}

    def add(self, product_id: str, quantity: int = 1) -> None:
        self.set(product_id, self._quantities.get(product_id, 0) + quantity)

    def set(self, product_id: str, quantity: int) -> None:
        if quantity < 0:
            raise CartError("quantity can't be negative")
        if quantity == 0:
            self._quantities.pop(product_id, None)
        else:
            self._quantities[product_id] = quantity

    @property
    def quantities(self) -> dict[str, int]:
        return dict(self._quantities)


class Promotion(ABC):
    stackable = True

    def __init__(self, label: str) -> None:
        self.label = label

    @abstractmethod
    def discount(self, lines: list[Line]) -> int: ...


class PercentOff(Promotion):
    stackable = False

    def __init__(self, percent: int, minimum: int = 0) -> None:
        super().__init__(f"{percent}% off")
        self._percent, self._minimum = percent, minimum

    def discount(self, lines: list[Line]) -> int:
        subtotal = sum(line.total for line in lines)
        return subtotal * self._percent // 100 if subtotal >= self._minimum else 0


class AmountOff(Promotion):
    stackable = False

    def __init__(self, amount: int, minimum: int) -> None:
        super().__init__(f"{amount} off")
        self._amount, self._minimum = amount, minimum

    def discount(self, lines: list[Line]) -> int:
        return self._amount if sum(line.total for line in lines) >= self._minimum else 0


class BuyXGetY(Promotion):
    def __init__(self, product_id: str, buy: int, free: int) -> None:
        super().__init__(f"buy {buy} get {free} free")
        self._product_id, self._buy, self._free = product_id, buy, free

    def discount(self, lines: list[Line]) -> int:
        group = self._buy + self._free
        return sum(
            line.quantity // group * self._free * line.product.price
            for line in lines if line.product.product_id == self._product_id
        )


@dataclass(frozen=True)
class Quote:
    lines: tuple[Line, ...]
    discounts: tuple[tuple[str, int], ...]
    tax: int

    @property
    def subtotal(self) -> int:
        return sum(line.total for line in self.lines)

    @property
    def total(self) -> int:
        return self.subtotal - sum(amount for _, amount in self.discounts) + self.tax


class PricingEngine:
    def __init__(self, catalogue: dict[str, Product], promotions: list[Promotion], tax_percent: int) -> None:
        self._catalogue = catalogue
        self._promotions = promotions
        self._tax_percent = tax_percent

    def quote(self, cart: Cart) -> Quote:
        lines = [Line(self._catalogue[pid], quantity) for pid, quantity in cart.quantities.items()]
        subtotal = sum(line.total for line in lines)
        offers = [(p, p.discount(lines)) for p in self._promotions]
        chosen = [(p.label, amount) for p, amount in offers if p.stackable and amount]
        exclusive = [(p.label, amount) for p, amount in offers if not p.stackable and amount]
        if exclusive:
            chosen.append(max(exclusive, key=lambda offer: offer[1]))
        discounts, left = [], subtotal
        for label, amount in chosen:  # never below zero
            discounts.append((label, min(amount, left)))
            left -= discounts[-1][1]
        return Quote(tuple(lines), tuple(discounts), tax=left * self._tax_percent // 100)


class Checkout:
    def __init__(self, engine: PricingEngine, stock: dict[str, int]) -> None:
        self._engine = engine
        self._stock = stock

    def place(self, cart: Cart, agreed_total: int) -> Quote:
        """agreed_total is what the customer saw on the screen."""
        quantities = cart.quantities
        if not quantities:
            raise CartError("the cart is empty")
        short = [pid for pid, quantity in quantities.items() if self._stock.get(pid, 0) < quantity]
        if short:
            raise CartError(f"not enough stock: {short}")
        quote = self._engine.quote(cart)
        if quote.total != agreed_total:
            raise CartError(f"the total changed from {agreed_total} to {quote.total}")
        for pid, quantity in quantities.items():
            self._stock[pid] -= quantity
        return quote


def main() -> None:
    catalogue = {"pen": Product("pen", "Pen", 1000), "bag": Product("bag", "Bag", 50_000)}
    promotions = [BuyXGetY("pen", buy=2, free=1), PercentOff(10), AmountOff(3000, minimum=40_000)]
    engine = PricingEngine(catalogue, promotions, tax_percent=18)

    print("Demo 1: stackable offers, plus the best of the others")
    cart = Cart()
    cart.add("pen", 3)
    cart.add("bag")
    quote = engine.quote(cart)
    print(f"  subtotal {quote.subtotal}, discounts {dict(quote.discounts)}, tax {quote.tax}, total {quote.total}")
    print(f"  asking again gives the same: {engine.quote(cart) == quote}")

    print("\nDemo 2: a price changes before checkout")
    checkout = Checkout(engine, stock={"pen": 3, "bag": 1})
    catalogue["bag"] = Product("bag", "Bag", 60_000)
    try:
        checkout.place(cart, agreed_total=quote.total)
    except CartError as error:
        print(f"  {error}")
    print(f"  order placed: {checkout.place(cart, agreed_total=engine.quote(cart).total).total}")

    print("\nDemo 3: no stock left")
    try:
        checkout.place(cart, agreed_total=0)
    except CartError as error:
        print(f"  {error}")


if __name__ == "__main__":
    main()

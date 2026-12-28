"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. items={} is one dictionary shared by every cart.
#   2. add() for a product that's already there replaces the quantity but adds
#      to the total: the two disagree.
#   3. remove() and set_quantity() don't update the total.
#   4. apply_coupon() can be applied again and again.
#   5. checkout() doesn't check the stock, which becomes negative, and might
#      have reduced some products before noticing a problem.
#   6. Floats for money.
#   Fix: calculate the total from the items every time.
# ---------------------------------------------------------------------------
class Cart:
    def __init__(self) -> None:
        self._items: dict[str, tuple[int, int]] = {}  # name -> (price, quantity)
        self._coupon_percent = 0

    def add(self, name: str, price: int, quantity: int) -> None:
        _, existing = self._items.get(name, (price, 0))
        self._items[name] = (price, existing + quantity)

    def remove(self, name: str) -> None:
        del self._items[name]

    def set_quantity(self, name: str, quantity: int) -> None:
        price, _ = self._items[name]
        self._items[name] = (price, quantity)

    def use_coupon(self, percent: int) -> None:
        self._coupon_percent = percent  # replaces an earlier one

    @property
    def total(self) -> int:
        subtotal = sum(price * quantity for price, quantity in self._items.values())
        return subtotal * (100 - self._coupon_percent) // 100

    def checkout(self, stock: dict[str, int]) -> int:
        short = [name for name, (_, quantity) in self._items.items() if stock.get(name, 0) < quantity]
        if short:
            raise ValueError(f"not enough stock: {short}")
        for name, (_, quantity) in self._items.items():
            stock[name] -= quantity
        return self.total


# ---------------------------------------------------------------------------
# Exercise 2: a list of steps, each working on the amount so far
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Item:
    category: str
    price: int
    quantity: int

    @property
    def total(self) -> int:
        return self.price * self.quantity


@dataclass(frozen=True)
class Order:
    items: tuple[Item, ...]
    first_order: bool = False


class Step(ABC):
    label: str

    @abstractmethod
    def change(self, order: Order, amount: int) -> int: ...


class CategoryBulk(Step):
    def __init__(self, category: str, quantity: int, percent: int) -> None:
        self.label = f"{percent}% off {quantity}+ {category}"
        self._category, self._quantity, self._percent = category, quantity, percent

    def change(self, order: Order, amount: int) -> int:
        matching = (i for i in order.items if i.category == self._category and i.quantity >= self._quantity)
        return -sum(item.total * self._percent // 100 for item in matching)


class FirstOrder(Step):
    label = "first order"

    def change(self, order: Order, amount: int) -> int:
        return -min(amount * 10 // 100, 200) if order.first_order else 0


class CouponAmount(Step):
    def __init__(self, code: str, off: int, minimum: int) -> None:
        self.label = f"coupon {code}"
        self._off, self._minimum = off, minimum

    def change(self, order: Order, amount: int) -> int:
        return -self._off if amount >= self._minimum else 0


class Shipping(Step):
    label = "shipping"

    def __init__(self, cost: int, free_from: int) -> None:
        self._cost, self._free_from = cost, free_from

    def change(self, order: Order, amount: int) -> int:
        return self._cost if amount < self._free_from else 0


class UnknownCoupon(Exception):
    pass


DISCOUNTS: list[Step] = [CategoryBulk("books", 3, 20), FirstOrder()]
SHIPPING = Shipping(cost=40, free_from=1000)
# A coupon decides which steps follow the normal discounts.
COUPONS: dict[str | None, list[Step]] = {
    None: [SHIPPING],
    "SAVE100": [CouponAmount("SAVE100", 100, minimum=500), SHIPPING],
    "FREESHIP": [],
}


def price_steps(order: Order, coupon: str | None = None) -> list[tuple[str, int]]:
    if coupon not in COUPONS:
        raise UnknownCoupon(coupon)
    steps = [("items", sum(item.total for item in order.items))]
    for step in DISCOUNTS + COUPONS[coupon]:
        if change := step.change(order, sum(amount for _, amount in steps)):
            steps.append((step.label, change))
    return steps


def final_price(order: Order, coupon: str | None = None) -> int:
    return sum(amount for _, amount in price_steps(order, coupon))


# ---------------------------------------------------------------------------
# Exercise 3: merging carts
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class CartItem:
    product_id: str
    quantity: int
    added_at: int


Resolve = Callable[[CartItem, CartItem], int]
STRATEGIES: dict[str, Resolve] = {
    "add": lambda a, b: a.quantity + b.quantity,
    "larger": lambda a, b: max(a.quantity, b.quantity),
    "newer": lambda a, b: max(a, b, key=lambda item: item.added_at).quantity,
}


@dataclass(frozen=True)
class SavedCart:
    items: tuple[CartItem, ...] = ()
    merged: frozenset[str] = frozenset()  # ids of guest carts already merged


@dataclass(frozen=True)
class MergeResult:
    cart: SavedCart
    reduced: tuple[str, ...]


def merge(
    guest_id: str, guest: tuple[CartItem, ...], saved: SavedCart, strategy: str, limits: dict[str, int]
) -> MergeResult:
    if guest_id in saved.merged:  # a repeated request changes nothing
        return MergeResult(saved, ())
    resolve = STRATEGIES[strategy]
    items = {item.product_id: item for item in saved.items}
    for item in guest:
        existing = items.get(item.product_id)
        if existing is not None:
            newest = max(existing.added_at, item.added_at)
            item = CartItem(item.product_id, resolve(existing, item), newest)
        items[item.product_id] = item
    reduced = tuple(pid for pid, item in items.items() if item.quantity > limits.get(pid, item.quantity))
    for pid in reduced:
        items[pid] = CartItem(pid, limits[pid], items[pid].added_at)
    return MergeResult(SavedCart(tuple(items.values()), saved.merged | {guest_id}), reduced)


def main() -> None:
    print("Exercise 1: a total that's always right")
    cart = Cart()
    cart.add("pen", 10, 2)
    cart.add("pen", 10, 1)
    cart.add("bag", 100, 1)
    cart.remove("bag")
    cart.use_coupon(10)
    cart.use_coupon(10)
    assert cart.total == 27
    stock = {"pen": 2}
    try:
        cart.checkout(stock)
    except ValueError as error:
        print(f"  {error}, stock unchanged: {stock}")

    print("\nExercise 2: price steps")
    books = Order((Item("books", 100, 5), Item("toys", 300, 1)), first_order=True)
    for label, amount in price_steps(books, "SAVE100"):
        print(f"  {label:<18} {amount:>5}")
    assert final_price(books, "SAVE100") == 800 - 100 - 70 - 100 + 40
    assert final_price(books, "FREESHIP") == 630 and final_price(books) == 670
    try:
        final_price(books, "SAVE1000")
    except UnknownCoupon as error:
        print(f"  unknown coupon: {error}")

    print("\nExercise 3: merging")
    guest = (CartItem("pen", 2, added_at=9), CartItem("bag", 1, added_at=9))
    saved = SavedCart((CartItem("pen", 4, added_at=1),))
    for strategy in STRATEGIES:
        result = merge("g1", guest, saved, strategy, limits={"pen": 5})
        quantities = {item.product_id: item.quantity for item in result.cart.items}
        print(f"  {strategy:<6} {quantities}, reduced {list(result.reduced)}")
    once = merge("g1", guest, saved, "add", limits={}).cart
    assert merge("g1", guest, once, "add", limits={}).cart == once and saved.items[0].quantity == 4


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. Why no prices or totals in the cart?
   They can be calculated, and stored copies go out of date: a price changes,
   or one method forgets to update the total. The cart keeps what the
   customer wants, and a quote is made from it when needed.

2. Which discounts can be combined?
   That's a business rule, so I'd make it visible: stackable promotions all
   apply, and of the exclusive ones only the best. The engine decides.
   Single promotions don't know about each other.

3. What must checkout check?
   Stock, prices and promotions, because all three may have changed since the
   page was shown. If the total differs from the one the customer saw, I stop
   and show the new one.

4. A double click on "Pay"?
   The client sends an idempotency key with the request. The server stores it
   with the order, and a second request with the same key returns the first
   order. Disabling the button helps, but isn't enough.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

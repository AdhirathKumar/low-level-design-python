"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

from collections.abc import Callable
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. add() only checks that some stock is left, not that it's enough, so the
#      stock becomes negative.
#   2. total() reads the live menu: a later price change changes an order that
#      was already placed.
#   3. Items from several restaurants can be mixed.
#   4. cancel() doesn't return the stock, and works in any state, even twice.
#   5. add() does nothing when an item is sold out, and tells nobody. A placed
#      order can still be changed.
#   Fix: a Cart that changes, and an Order that's a fixed snapshot.
# ---------------------------------------------------------------------------
class OrderError(Exception):
    pass


class Restaurant:
    def __init__(self, name: str, prices: dict[str, int], stock: dict[str, int]) -> None:
        self.name = name
        self.prices = prices
        self._stock = stock

    def stock(self, item: str) -> int:
        return self._stock[item]

    def take(self, wanted: dict[str, int]) -> None:
        short = [item for item, quantity in wanted.items() if self._stock.get(item, 0) < quantity]
        if short:
            raise OrderError(f"not enough: {short}")
        for item, quantity in wanted.items():
            self._stock[item] -= quantity

    def give_back(self, items: dict[str, int]) -> None:
        for item, quantity in items.items():
            self._stock[item] += quantity


@dataclass(frozen=True)
class Line:
    item: str
    price: int
    quantity: int


class Order:
    def __init__(self, restaurant: Restaurant, lines: tuple[Line, ...]) -> None:
        self._restaurant = restaurant
        self.lines = lines
        self.status = "placed"

    @property
    def total(self) -> int:
        return sum(line.price * line.quantity for line in self.lines)

    def cancel(self) -> None:
        if self.status != "placed":
            raise OrderError(f"can't cancel when {self.status}")
        self.status = "cancelled"
        self._restaurant.give_back({line.item: line.quantity for line in self.lines})


class Cart:
    def __init__(self, restaurant: Restaurant) -> None:
        self._restaurant = restaurant  # so one cart means one restaurant
        self._items: dict[str, int] = {}

    def add(self, item: str, quantity: int) -> None:
        if item not in self._restaurant.prices or quantity <= 0:
            raise OrderError(f"can't add {quantity} x {item}")
        self._items[item] = self._items.get(item, 0) + quantity

    def place(self) -> Order:
        if not self._items:
            raise OrderError("the cart is empty")
        self._restaurant.take(self._items)
        lines = tuple(Line(i, self._restaurant.prices[i], q) for i, q in self._items.items())
        self._items = {}
        return Order(self._restaurant, lines)


# ---------------------------------------------------------------------------
# Exercise 2: steps and messages as data
# ---------------------------------------------------------------------------
NEXT = {"placed": {"accepted"}, "accepted": {"ready"}, "ready": {"picked_up"}, "picked_up": {"delivered"}}
MESSAGES = {
    "accepted": [("customer", "accepted")],
    "ready": [("partner", "ready for pickup"), ("customer", "ready")],
    "picked_up": [("customer", "on the way")],  # the new step
    "delivered": [("customer", "enjoy"), ("restaurant", "delivered")],
}


class TrackedOrder:
    def __init__(self, now: int, send: Callable[[str, str], None]) -> None:
        self._timeline = [("placed", now)]
        self._send = send

    @property
    def status(self) -> str:
        return self._timeline[-1][0]

    @property
    def timeline(self) -> tuple[tuple[str, int], ...]:
        return tuple(self._timeline)

    def update(self, status: str, now: int) -> None:
        if status not in NEXT.get(self.status, set()):
            raise OrderError(f"can't go from {self.status} to {status}")
        self._timeline.append((status, now))
        for role, text in MESSAGES.get(status, []):
            self._send(role, text)

    def duration(self, start: str, end: str) -> int:
        times = dict(self._timeline)
        return times[end] - times[start]


# ---------------------------------------------------------------------------
# Exercise 3: assignment by waiting cost
# ---------------------------------------------------------------------------
@dataclass
class Partner:
    name: str
    position: int
    free: bool = True


@dataclass(frozen=True)
class Pickup:
    order_id: str
    position: int
    ready_at: int


@dataclass(frozen=True)
class Assignment:
    order_id: str
    partner: str
    cost: int


class Assigner:
    FOOD_WAITS = 2
    PARTNER_WAITS = 1

    def __init__(self, partners: list[Partner], accepts: Callable[[Partner, Pickup], bool]) -> None:
        self._partners = partners
        self._accepts = accepts
        self._refused: set[tuple[str, str]] = set()
        self._queue: list[Pickup] = []

    @property
    def waiting(self) -> list[str]:
        return [pickup.order_id for pickup in self._queue]

    def cost(self, partner: Partner, pickup: Pickup, now: int) -> int:
        late = now + abs(partner.position - pickup.position) - pickup.ready_at
        return late * self.FOOD_WAITS if late > 0 else -late * self.PARTNER_WAITS

    def assign(self, pickup: Pickup, now: int) -> Assignment | None:
        candidates = [
            p for p in self._partners if p.free and (p.name, pickup.order_id) not in self._refused
        ]
        for partner in sorted(candidates, key=lambda p: (self.cost(p, pickup, now), p.name)):
            if self._accepts(partner, pickup):
                partner.free = False
                return Assignment(pickup.order_id, partner.name, self.cost(partner, pickup, now))
            self._refused.add((partner.name, pickup.order_id))
        if pickup not in self._queue:
            self._queue.append(pickup)
        return None

    def partner_free(self, partner: Partner, position: int, now: int) -> Assignment | None:
        partner.free, partner.position = True, position
        for pickup in sorted(self._queue, key=lambda p: p.ready_at):
            if (assignment := self.assign(pickup, now)) is not None:
                self._queue.remove(pickup)
                return assignment
        return None


def main() -> None:
    print("Exercise 1: a cart that changes, an order that doesn't")
    place = Restaurant("Spice Route", {"dosa": 80}, {"dosa": 2})
    cart = Cart(place)
    cart.add("dosa", 5)
    try:
        cart.place()
    except OrderError as error:
        print(f"  {error}, stock still {place.stock('dosa')}")
    cart = Cart(place)
    cart.add("dosa", 2)
    order = cart.place()
    place.prices["dosa"] = 500
    assert order.total == 160 and place.stock("dosa") == 0
    order.cancel()
    assert place.stock("dosa") == 2

    print("\nExercise 2: steps, messages and times")
    sent: list[tuple[str, str]] = []
    tracked = TrackedOrder(now=0, send=lambda role, text: sent.append((role, text)))
    for status, now in (("accepted", 2), ("ready", 17), ("picked_up", 20), ("delivered", 41)):
        tracked.update(status, now)
    print(f"  cooking {tracked.duration('accepted', 'ready')} min, {len(sent)} messages")
    try:
        tracked.update("ready", 50)
    except OrderError as error:
        print(f"  {error}")

    print("\nExercise 3: assignment")
    near, far = Partner("near", 1), Partner("far", 10)
    picky = {("near", "o2")}
    assigner = Assigner([near, far], accepts=lambda p, o: (p.name, o.order_id) not in picky)
    # Ready in 10 minutes: the partner who is 10 away arrives exactly on time.
    assert assigner.assign(Pickup("o1", 0, ready_at=10), now=0) == Assignment("o1", "far", 0)
    assert assigner.assign(Pickup("o2", 0, ready_at=0), now=0) is None  # near refuses
    assert assigner.assign(Pickup("o3", 0, ready_at=0), now=0) == Assignment("o3", "near", 2)
    assert assigner.assign(Pickup("o4", 0, ready_at=5), now=0) is None
    print(f"  waiting: {assigner.waiting}")
    print(f"  far is free again: {assigner.partner_free(far, position=2, now=20)}")
    assert assigner.waiting == ["o4"]
    assert assigner.partner_free(near, position=0, now=21) == Assignment("o4", "near", 32)


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. Why copy name and price?
   An order is a record of an agreement at one moment. If it pointed to the
   menu, a price change would alter past orders and invoices. The cart may
   show live prices; the order must not.

2. Only the right person?
   The transition table stores the allowed roles next to each step. The order
   checks both the step and the role, so no endpoint can forget it. The role
   itself comes from authentication.

3. Different from ride sharing?
   There are three parties instead of two, a cart with stock and prices, and
   cooking time between ordering and pickup. So assignment is about timing,
   not only about distance.

4. When to assign a partner?
   Ideally so that they arrive as the food becomes ready. Too early wastes
   the partner's time, too late lets food get cold. I'd start when the travel
   time is about the remaining cooking time, and keep the rule in a strategy.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

import threading
from collections import Counter, defaultdict
from collections.abc import Callable
from dataclasses import dataclass
from decimal import Decimal


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. apply() sends emails, so each time the account is loaded they're sent
#      again. Side effects belong to the moment of recording.
#   2. apply() checks the balance. If the rules change, old accounts can't be
#      loaded any more. Checks belong in withdraw().
#   3. No version check: two copies both see enough money, and both withdraw.
#   4. fix_last() changes history. Add a correcting event instead. The balance
#      isn't updated either.
#   5. Unknown event types are ignored silently.
#   6. Events are dicts, so anyone can change them.
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Deposited:
    amount: int


@dataclass(frozen=True)
class Withdrawn:
    amount: int


@dataclass(frozen=True)
class Corrected:
    difference: int
    reason: str


class Conflict(Exception):
    pass


class EventLog:
    def __init__(self) -> None:
        self._events: list[object] = []
        self._lock = threading.Lock()

    def read(self) -> tuple[object, ...]:
        return tuple(self._events)

    def append(self, event: object, expected_version: int) -> None:
        with self._lock:
            if len(self._events) != expected_version:
                raise Conflict
            self._events.append(event)


class Account:
    def __init__(self, log: EventLog, mailer: list[str]) -> None:
        self._log = log
        self._mailer = mailer
        self._version = 0
        self.balance = 0
        for event in log.read():
            self._apply(event)

    def _apply(self, event: object) -> None:
        match event:
            case Deposited(amount):
                self.balance += amount
            case Withdrawn(amount):
                self.balance -= amount
            case Corrected(difference, _):
                self.balance += difference
            case _:
                raise TypeError(f"unknown event {event!r}")
        self._version += 1

    def _record(self, event: object) -> None:
        self._log.append(event, self._version)
        self._apply(event)

    def deposit(self, amount: int) -> None:
        self._record(Deposited(amount))

    def withdraw(self, amount: int) -> None:
        if amount > self.balance:
            raise ValueError("insufficient")
        self._record(Withdrawn(amount))
        self._mailer.append(f"you withdrew {amount}")

    def correct(self, difference: int, reason: str) -> None:
        self._record(Corrected(difference, reason))


# ---------------------------------------------------------------------------
# Exercise 2: upcasting
#   float("19.99") * 100 is 1998.9999999999998, and int() makes that 1998: a
#   lost paisa. Decimal is exact.
# ---------------------------------------------------------------------------
Raw = dict[str, object]


@dataclass(frozen=True)
class Sale:
    price_paise: int
    quantity: int


@dataclass(frozen=True)
class Refund:
    amount_paise: int


def sale_1_to_2(event: Raw) -> Raw:
    return {"type": "sale", "v": 2, "price_paise": int(Decimal(str(event["price"])) * 100)}


def sale_2_to_3(event: Raw) -> Raw:
    return {**event, "v": 3, "quantity": 1}  # a new dict: the original stays


def refund_1_to_2(event: Raw) -> Raw:
    return {**event, "v": 2, "amount": event["amount"] * 100}


UPCASTERS: dict[tuple[str, int], Callable[[Raw], Raw]] = {
    ("sale", 1): sale_1_to_2, ("sale", 2): sale_2_to_3, ("refund", 1): refund_1_to_2,
}
NEWEST: dict[str, tuple[int, Callable[[Raw], object]]] = {
    "sale": (3, lambda e: Sale(e["price_paise"], e["quantity"])),
    "refund": (2, lambda e: Refund(e["amount"])),
}


def load(event: Raw) -> object:
    kind = event["type"]
    if kind not in NEWEST:
        raise ValueError(f"unknown event type {kind!r}")
    newest, build = NEWEST[kind]
    while (version := event.get("v", 1)) < newest:
        event = UPCASTERS[(kind, version)](event)
    if version > newest:
        raise ValueError(f"{kind} v{version} is newer than this program (v{newest})")
    return build(event)


def total(events: list[Raw]) -> int:
    result = 0
    for event in map(load, events):
        match event:
            case Sale(price, quantity):
                result += price * quantity
            case Refund(amount):
                result -= amount
    return result


# ---------------------------------------------------------------------------
# Exercise 3: cart
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class ItemAdded:
    product: str


@dataclass(frozen=True)
class ItemRemoved:
    product: str


@dataclass(frozen=True)
class CheckedOut:
    pass


CartEvent = ItemAdded | ItemRemoved | CheckedOut


class Cart:
    def __init__(self, events: tuple[CartEvent, ...]) -> None:
        self.items: Counter[str] = Counter()
        self.checked_out = False
        self.version = 0
        self.last: CartEvent | None = None
        for event in events:
            self._apply(event)

    def _apply(self, event: CartEvent) -> None:
        match event:
            case ItemAdded(product):
                self.items[product] += 1
            case ItemRemoved(product):
                self.items[product] -= 1
            case CheckedOut():
                self.checked_out = True
        self.version += 1
        self.last = event

    # Deciding: each method returns the event that should be recorded.
    def _ensure_open(self) -> None:
        if self.checked_out:
            raise ValueError("already checked out")

    def add(self, product: str) -> CartEvent:
        self._ensure_open()
        return ItemAdded(product)

    def remove(self, product: str) -> CartEvent:
        self._ensure_open()
        if self.items[product] <= 0:
            raise ValueError(f"{product} is not in the cart")
        return ItemRemoved(product)

    def check_out(self) -> CartEvent:
        self._ensure_open()
        if not +self.items:  # + drops products with a count of 0
            raise ValueError("the cart is empty")
        return CheckedOut()

    def undo(self) -> CartEvent:
        self._ensure_open()
        match self.last:
            case ItemAdded(product):
                return ItemRemoved(product)
            case ItemRemoved(product):
                return ItemAdded(product)
            case _:
                raise ValueError("nothing to undo")


class CartStore:
    def __init__(self) -> None:
        self._streams: defaultdict[str, list[CartEvent]] = defaultdict(list)
        self._all: list[tuple[str, CartEvent]] = []
        self._subscribers: list[Callable[[str, CartEvent], None]] = []
        self._lock = threading.Lock()

    def subscribe(self, subscriber: Callable[[str, CartEvent], None], from_start: bool = False) -> None:
        with self._lock:  # so no event is missed or seen twice
            if from_start:
                for cart_id, event in self._all:
                    subscriber(cart_id, event)
            self._subscribers.append(subscriber)

    def read(self, cart_id: str) -> tuple[CartEvent, ...]:
        with self._lock:
            return tuple(self._streams[cart_id])

    def append(self, cart_id: str, event: CartEvent, expected_version: int) -> None:
        with self._lock:
            if len(self._streams[cart_id]) != expected_version:
                raise Conflict
            self._streams[cart_id].append(event)
            self._all.append((cart_id, event))
            for subscriber in self._subscribers:
                subscriber(cart_id, event)


class CartService:
    ATTEMPTS = 3

    def __init__(self, store: CartStore) -> None:
        self._store = store

    def handle(self, cart_id: str, command: Callable[[Cart], CartEvent]) -> None:
        for attempt in range(1, self.ATTEMPTS + 1):
            cart = Cart(self._store.read(cart_id))
            event = command(cart)  # decide again with the newest state
            try:
                self._store.append(cart_id, event, cart.version)
                return
            except Conflict:
                if attempt == self.ATTEMPTS:
                    raise

    def undo(self, cart_id: str) -> None:
        self.handle(cart_id, Cart.undo)


class AbandonedProducts:
    """Counts products that were removed and not in the cart at checkout."""

    def __init__(self) -> None:
        self._carts: defaultdict[str, Counter[str]] = defaultdict(Counter)
        self._removed: defaultdict[str, Counter[str]] = defaultdict(Counter)

    def __call__(self, cart_id: str, event: CartEvent) -> None:
        match event:
            case ItemAdded(product):
                self._carts[cart_id][product] += 1
            case ItemRemoved(product):
                self._carts[cart_id][product] -= 1
                self._removed[cart_id][product] += 1
            case CheckedOut():
                for product, count in self._carts[cart_id].items():
                    if count > 0:
                        del self._removed[cart_id][product]  # bought after all

    def counts(self) -> dict[str, int]:
        return dict(sum(self._removed.values(), Counter()))


def main() -> None:
    print("Exercise 1: events that can be trusted")
    log, mails = EventLog(), []
    account, stale = Account(log, mails), Account(log, mails)
    account.deposit(100)
    try:
        stale.deposit(1)
    except Conflict:
        print("  an outdated copy can't write")
    account.withdraw(30)
    account.correct(+5, "bank error")
    reloaded = Account(log, mails)
    assert reloaded.balance == 75 and mails == ["you withdrew 30"]
    print(f"  balance {reloaded.balance}, emails sent: {len(mails)}")

    print("\nExercise 2: old versions")
    events: list[Raw] = [
        {"type": "sale", "price": "19.99"}, {"type": "sale", "v": 2, "price_paise": 500},
        {"type": "sale", "v": 3, "price_paise": 100, "quantity": 3},
        {"type": "refund", "amount": 2}, {"type": "refund", "v": 2, "amount": 50},
    ]
    assert total(events) == 1999 + 500 + 300 - 200 - 50 and events[0] == {"type": "sale", "price": "19.99"}
    print(f"  total {total(events)}")
    for bad in ({"type": "gift"}, {"type": "sale", "v": 9}):
        try:
            load(bad)
        except ValueError as error:
            print(f"  {error}")

    print("\nExercise 3: cart")
    store, early = CartStore(), AbandonedProducts()
    store.subscribe(early)
    service = CartService(store)
    for product in ("pen", "bag", "cup"):
        service.handle("c1", lambda cart, p=product: cart.add(p))
    service.handle("c1", lambda cart: cart.remove("bag"))
    service.handle("c1", lambda cart: cart.remove("cup"))
    service.undo("c1")  # the cup is back
    service.handle("c1", Cart.check_out)
    try:
        service.undo("c1")
    except ValueError as error:
        print(f"  undo: {error}")
    late = AbandonedProducts()
    store.subscribe(late, from_start=True)
    assert early.counts() == late.counts() == {"bag": 1}
    print(f"  {len(store.read('c1'))} events, abandoned: {late.counts()}")

    interruptions = iter([True, True, False])

    def add_with_conflict(cart: Cart) -> CartEvent:
        if next(interruptions):  # someone else is faster, twice
            store.append("c2", ItemAdded("other"), cart.version)
        return cart.add("mine")

    service.handle("c2", add_with_conflict)
    assert Cart(store.read("c2")).items == Counter({"other": 2, "mine": 1})
    print("  succeeded on the third attempt")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. What is event sourcing, and when not?
   Storing every change as an event, and calculating the state from them. It
   suits areas where the history matters: accounts, orders, audits. I
   wouldn't use it for simple data such as user profiles, because reading,
   changing formats and deleting data all become harder.

2. Why does applying never fail?
   An event is a fact. It was checked when it was recorded. If applying it
   could fail, a changed rule would make old data unreadable. New rules only
   apply to new decisions.

3. Two changes at once?
   Each writer sends the version it has read. The store accepts the write
   only if that's still the newest version. The loser loads again, and
   decides again with the new state.

4. Fast after years?
   Snapshots: the saved state at a certain version, plus the events after
   it. For lists and searches I use projections, which are kept up to date
   and never need a replay for a single request.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

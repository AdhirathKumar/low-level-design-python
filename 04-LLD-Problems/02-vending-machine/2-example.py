"""Vending Machine in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

from collections import Counter
from dataclasses import dataclass

COINS = (50, 20, 10, 5, 2, 1)


class VendingError(Exception):
    pass


@dataclass
class Slot:
    product: str
    price: int
    count: int


class CashBox:
    """Knows how many of each coin there are, so it knows if change is possible."""

    def __init__(self, coins: dict[int, int] | None = None) -> None:
        self._coins = Counter(coins or {})

    def add(self, coin: int) -> None:
        self._coins[coin] += 1

    def remove(self, coins: Counter[int]) -> None:
        self._coins -= coins

    @property
    def total(self) -> int:
        return sum(coin * count for coin, count in self._coins.items())

    def plan_change(self, amount: int) -> Counter[int]:
        """Return coins that add up to amount. Changes nothing."""
        plan = self._plan(amount, COINS)
        if plan is None:
            raise VendingError("can't give exact change")
        return Counter(plan)

    def _plan(self, amount: int, coins: tuple[int, ...]) -> dict[int, int] | None:
        if amount == 0:
            return {}
        if not coins:
            return None
        coin, smaller = coins[0], coins[1:]
        # Prefer many large coins, but try fewer when that leads nowhere.
        for count in range(min(amount // coin, self._coins[coin]), -1, -1):
            rest = self._plan(amount - coin * count, smaller)
            if rest is not None:
                return {coin: count, **rest} if count else rest
        return None


class VendingMachine:
    def __init__(self, slots: dict[str, Slot], cash: CashBox) -> None:
        self._slots = slots
        self._cash = cash
        self._credit = 0
        self._inserted: Counter[int] = Counter()

    @property
    def credit(self) -> int:
        return self._credit

    def insert(self, coin: int) -> None:
        if coin not in COINS:
            raise VendingError(f"{coin} is not accepted")
        self._cash.add(coin)
        self._inserted[coin] += 1
        self._credit += coin

    def select(self, code: str) -> tuple[str, dict[int, int]]:
        # Check everything first...
        slot = self._slots.get(code)
        if slot is None:
            raise VendingError(f"no slot {code}")
        if slot.count == 0:
            raise VendingError(f"{slot.product} is sold out")
        if self._credit < slot.price:
            raise VendingError(f"insert {slot.price - self._credit} more")
        change = self._cash.plan_change(self._credit - slot.price)
        # ...then change everything.
        slot.count -= 1
        self._cash.remove(change)
        self._reset()
        return slot.product, dict(change)

    def cancel(self) -> dict[int, int]:
        refund = self._inserted  # the same coins always work as a refund
        self._cash.remove(refund)
        self._reset()
        return dict(refund)

    def _reset(self) -> None:
        self._credit = 0
        self._inserted = Counter()

    def refill(self, code: str, count: int) -> None:
        if count <= 0:
            raise ValueError("count must be positive")
        self._slots[code].count += count


def main() -> None:
    slots = {"A1": Slot("water", 20, 5), "A2": Slot("chips", 35, 1)}
    machine = VendingMachine(slots, CashBox({10: 1, 5: 1}))

    def attempt(code: str) -> None:
        try:
            print(f"  {code}: {machine.select(code)}")
        except VendingError as error:
            print(f"  {code}: {error} (credit {machine.credit})")

    print("Demo 1: not enough money, then enough")
    machine.insert(20)
    attempt("A2")
    machine.insert(20)
    attempt("A2")

    print("\nDemo 2: sold out, and the money can be returned")
    machine.insert(50)
    attempt("A2")
    print(f"  cancel: {machine.cancel()}")

    print("\nDemo 3: a sale that needs change the machine doesn't have")
    empty = VendingMachine({"A1": Slot("water", 20, 5)}, CashBox())
    empty.insert(50)
    try:
        empty.select("A1")
    except VendingError as error:
        print(f"  {error}; credit is still {empty.credit}")

    print("\nDemo 4: largest-first alone would fail here")
    print(f"  60 from one 50 and three 20s: {dict(CashBox({50: 1, 20: 3}).plan_change(60))}")


if __name__ == "__main__":
    main()

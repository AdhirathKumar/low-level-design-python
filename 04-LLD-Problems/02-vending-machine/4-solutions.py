"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

from collections import Counter


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. select() reduces the stock before checking anything, so failed attempts
#      lose items.
#   2. For a sold-out item it has already taken the money, and returns None.
#   3. cancel() doesn't reset the credit, so the money can be taken twice.
#   4. After a sale the remaining credit stays in the machine and isn't
#      returned as change.
#   5. Every failure returns None, so nobody knows why. An unknown code raises
#      a bare KeyError.
#
# Exercise 2 needs the same rules, so both exercises share this version.
# ---------------------------------------------------------------------------
class VendingError(Exception):
    """Parent of everything a customer can do wrong."""


class UnknownSlot(VendingError):
    pass


class SoldOut(VendingError):
    pass


class NotEnoughMoney(VendingError):
    def __init__(self, missing: int) -> None:
        super().__init__(f"{missing} more needed")
        self.missing = missing


class Slot:
    def __init__(self, name: str, price: int, count: int) -> None:
        self.name = name
        self.price = price
        self._count = count

    @property
    def count(self) -> int:
        return self._count

    def ensure_available(self) -> None:
        if self._count == 0:
            raise SoldOut(self.name)

    def take_one(self) -> None:
        self.ensure_available()
        self._count -= 1


class Machine:
    def __init__(self, slots: dict[str, Slot]) -> None:
        self._slots = slots
        self._credit = 0
        self.cash = 0

    @property
    def credit(self) -> int:
        return self._credit

    def insert(self, amount: int) -> None:
        if amount <= 0:
            raise ValueError("amount must be positive")
        self._credit += amount

    def select(self, code: str) -> tuple[str, int]:
        slot = self._slots.get(code)
        if slot is None:
            raise UnknownSlot(code)
        slot.ensure_available()
        if self._credit < slot.price:
            raise NotEnoughMoney(slot.price - self._credit)
        slot.take_one()
        self.cash += slot.price
        change, self._credit = self._credit - slot.price, 0
        return slot.name, change

    def cancel(self) -> int:
        refund, self._credit = self._credit, 0
        return refund


# ---------------------------------------------------------------------------
# Exercise 3: fewest coins with limited counts (dynamic programming).
# best[a] is the smallest number of coins that make amount a, using the coin
# values handled so far. used[i][a] remembers how many of coin i that took.
# ---------------------------------------------------------------------------
class NoExactChange(Exception):
    pass


class ChangeMaker:
    def __init__(self, coins: dict[int, int]) -> None:
        self._coins = Counter(coins)

    @property
    def coins(self) -> dict[int, int]:
        return dict(self._coins)

    def make(self, amount: int) -> dict[int, int]:
        plan = self._plan(amount)
        self._coins -= Counter(plan)
        return plan

    def _plan(self, amount: int) -> dict[int, int]:
        values = [value for value, count in self._coins.items() if count > 0]
        infinity = float("inf")
        best: list[float] = [0] + [infinity] * amount
        used: list[list[int]] = []
        for value in values:
            new_best, counts = list(best), [0] * (amount + 1)
            for target in range(value, amount + 1):
                most = min(self._coins[value], target // value)
                for count in range(1, most + 1):
                    total = best[target - count * value] + count
                    if total < new_best[target]:
                        new_best[target], counts[target] = total, count
            best = new_best
            used.append(counts)
        if best[amount] == infinity:
            raise NoExactChange(amount)
        plan: dict[int, int] = {}
        for value, counts in zip(reversed(values), reversed(used)):  # walk back
            if counts[amount]:
                plan[value] = counts[amount]
                amount -= value * counts[amount]
        return plan


def main() -> None:
    print("Exercises 1 and 2: failures cost nothing and explain themselves")
    machine = Machine({"A1": Slot("water", 20, 1)})
    for code, amount in (("A1", 5), ("B9", 0), ("A1", 20), ("A1", 30)):
        if amount:
            machine.insert(amount)
        try:
            print(f"  {code}: sold {machine.select(code)}")
        except VendingError as error:
            print(f"  {code}: {type(error).__name__} ({error}), credit {machine.credit}")
    assert machine.cancel() == 30 and machine.cancel() == 0 and machine.cash == 20

    print("\nExercise 3: fewest coins")
    assert ChangeMaker({50: 1, 20: 3}).make(60) == {20: 3}
    assert ChangeMaker({4: 1, 3: 2, 1: 2}).make(6) == {3: 2}
    maker = ChangeMaker({value: 200 for value in (50, 20, 10, 5, 2, 1)})
    print(f"  990: {maker.make(990)}")
    limited = ChangeMaker({5: 1, 2: 1})
    try:
        limited.make(6)
    except NoExactChange as error:
        print(f"  {error}: impossible, coins unchanged: {limited.coins}")
    assert limited.coins == {5: 1, 2: 1} and limited.make(0) == {}


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. The states?
   Idle and HasMoney. Inserting moves to HasMoney or stays there. A finished
   sale or a cancel goes back to Idle. A failed selection stays in HasMoney.

2. State pattern or not?
   With two states that differ only in whether there's credit, a simple check
   is clearer. With maintenance mode, sold-out mode and card processing, each
   with its own behaviour for every button, I'd use state classes.

3. Why check first, then change?
   So that a failure leaves the machine exactly as it was. If I reduce stock
   and then find there isn't enough money, I must remember to undo it, and
   sooner or later one path is missed.

4. Card payments?
   Put payment behind an interface with authorise, capture and cancel. Cash
   and card implement it. The machine authorises, dispenses, then captures,
   and cancels the authorisation if dispensing fails.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

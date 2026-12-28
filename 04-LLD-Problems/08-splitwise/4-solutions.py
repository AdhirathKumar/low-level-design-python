"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

from abc import ABC, abstractmethod
from collections import defaultdict


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. 100 / 3 rounded is 33.33, and three shares make 99.99: money is lost.
#   2. `=` replaces the earlier debt for the same pair instead of adding.
#   3. Percentages aren't checked: 50 + 30 leaves 20 % unpaid.
#   4. zip() silently ignores missing or extra values.
#   5. Floats for money.
#   (The payer also "owes" themselves. It cancels out in balance(), but it
#   would show up in a list of debts.)
#   The strategies and the ledger below fix all of these.
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Exercise 2: strategies. Subclasses give weights or fixed parts; split() is
# written once and always checks the sum.
# ---------------------------------------------------------------------------
def distribute(total: int, weights: dict[str, int]) -> dict[str, int]:
    """Share out a total by weight, in whole units, without losing any."""
    whole = sum(weights.values())
    if whole <= 0 or any(weight < 0 for weight in weights.values()):
        raise ValueError("weights must be positive")
    shares = {person: total * weight // whole for person, weight in weights.items()}
    by_loss = sorted(weights, key=lambda p: total * weights[p] % whole, reverse=True)
    for person in by_loss[:total - sum(shares.values())]:
        shares[person] += 1
    return shares


class Split(ABC):
    def split(self, total: int) -> dict[str, int]:
        shares = self._shares(total)
        if sum(shares.values()) != total:
            raise ValueError(f"shares add up to {sum(shares.values())}, not {total}")
        return shares

    @abstractmethod
    def _shares(self, total: int) -> dict[str, int]: ...


class Equal(Split):
    def __init__(self, *people: str) -> None:
        self._people = people

    def _shares(self, total: int) -> dict[str, int]:
        return distribute(total, dict.fromkeys(self._people, 1))


class Exact(Split):
    def __init__(self, amounts: dict[str, int]) -> None:
        self._amounts = amounts

    def _shares(self, total: int) -> dict[str, int]:
        return dict(self._amounts)


class ByShares(Split):
    def __init__(self, shares: dict[str, int]) -> None:
        self._weights = shares

    def _shares(self, total: int) -> dict[str, int]:
        return distribute(total, self._weights)


class Adjusted(Split):
    def __init__(self, people: list[str], extra: dict[str, int]) -> None:
        self._people = people
        self._extra = extra

    def _shares(self, total: int) -> dict[str, int]:
        rest = total - sum(self._extra.values())
        if rest < 0:
            raise ValueError("the extras are more than the total")
        shares = distribute(rest, dict.fromkeys(self._people, 1))
        for person, amount in self._extra.items():
            shares[person] += amount
        return shares


# ---------------------------------------------------------------------------
# Exercise 3: pairwise ledger. Only one direction per pair is ever stored.
# ---------------------------------------------------------------------------
class Ledger:
    def __init__(self) -> None:
        self._owes: defaultdict[str, dict[str, int]] = defaultdict(dict)

    def record(self, payer: str, shares: dict[str, int]) -> None:
        for person, share in shares.items():
            if person != payer:
                self._add(person, payer, share)

    def _add(self, debtor: str, creditor: str, amount: int) -> None:
        opposite = self._owes[creditor].pop(debtor, 0)
        net = self._owes[debtor].pop(creditor, 0) + amount - opposite
        if net > 0:
            self._owes[debtor][creditor] = net
        elif net < 0:
            self._owes[creditor][debtor] = -net

    def debt(self, debtor: str, creditor: str) -> int:
        return self._owes[debtor].get(creditor, 0)

    def settle(self, debtor: str, creditor: str, amount: int) -> None:
        if not 0 < amount <= self.debt(debtor, creditor):
            raise ValueError(f"{debtor} owes {creditor} {self.debt(debtor, creditor)}")
        self._add(debtor, creditor, -amount)

    def balance(self, person: str) -> int:
        owed = sum(debts.get(person, 0) for debts in self._owes.values())
        return owed - sum(self._owes[person].values())

    def statement(self, person: str) -> list[str]:
        lines = [(name, f"owes {name} {amount}") for name, amount in self._owes[person].items()]
        lines += [
            (name, f"is owed {debts[person]} by {name}")
            for name, debts in self._owes.items() if person in debts
        ]
        return [line for _, line in sorted(lines)]

    def cancel_cycles(self) -> None:
        while cycle := self._find_cycle():
            pairs = list(zip(cycle, cycle[1:] + cycle[:1]))
            smallest = min(self.debt(a, b) for a, b in pairs)
            for a, b in pairs:  # everyone pays and receives the same amount less
                self._add(a, b, -smallest)

    def _find_cycle(self) -> list[str] | None:
        finished: set[str] = set()

        def visit(person: str, path: list[str]) -> list[str] | None:
            if person in path:
                return path[path.index(person):]
            if person in finished:
                return None
            for creditor in list(self._owes.get(person, ())):
                if cycle := visit(creditor, [*path, person]):
                    return cycle
            finished.add(person)
            return None

        for person in list(self._owes):
            if cycle := visit(person, []):
                return cycle
        return None


def main() -> None:
    print("Exercises 1 and 2: splits that add up")
    for split in (
        Equal("a", "b", "c"),
        ByShares({"a": 2, "b": 1}),
        Exact({"a": 70, "b": 30}),
        Adjusted(["a", "b", "c"], extra={"c": 10}),
    ):
        shares = split.split(100)
        assert sum(shares.values()) == 100
        print(f"  {type(split).__name__:<9} {shares}")
    try:
        Exact({"a": 70, "b": 20}).split(100)
    except ValueError as error:
        print(f"  refused: {error}")

    print("\nExercise 3: pairwise debts")
    ledger = Ledger()
    ledger.record("ravi", {"asha": 50, "ravi": 50})
    ledger.record("asha", {"ravi": 20, "mira": 20})
    assert ledger.debt("asha", "ravi") == 30 and ledger.debt("ravi", "asha") == 0
    print(f"  asha: {ledger.statement('asha')}")
    try:
        ledger.settle("asha", "ravi", 31)
    except ValueError as error:
        print(f"  paying 31: refused ({error})")
    ledger.settle("asha", "ravi", 30)
    assert ledger.statement("ravi") == []

    circle = Ledger()
    for debtor, creditor, amount in (("a", "b", 10), ("b", "c", 15), ("c", "a", 10)):
        circle.record(creditor, {debtor: amount})
    before = [circle.balance(person) for person in "abc"]
    circle.cancel_cycles()
    assert [circle.balance(person) for person in "abc"] == before
    print(f"  after removing the cycle: b {circle.statement('b')}, a {circle.statement('a')}")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. How do you store money?
   As whole numbers of the smallest unit, or as Decimal. Floats can't
   represent most decimal fractions exactly, so sums drift, and money must
   always add up.

2. 100 between three?
   Divide with remainder: 33 each, 1 left over. The leftover units go to the
   first people, giving 34, 33, 33. The rule is that shares add up to the
   total.

3. How does simplification work?
   Work out each person's net balance, then repeatedly let the largest debtor
   pay the largest creditor. It needs at most n - 1 payments. It isn't always
   the minimum, because finding that is NP-hard.

4. An expense was wrong?
   I wouldn't edit history silently. I'd add a reversing entry and a correct
   one, or mark the expense as deleted and recalculate the balances from the
   remaining ones. Either way there's a record of what happened.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

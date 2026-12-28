"""Splitwise / Expense Sharing in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

import heapq
from abc import ABC, abstractmethod
from collections import defaultdict
from dataclasses import dataclass


class InvalidSplit(ValueError):
    pass


# All amounts are whole paise.
class SplitStrategy(ABC):
    @abstractmethod
    def shares(self, total: int) -> dict[str, int]: ...


class EqualSplit(SplitStrategy):
    def __init__(self, people: list[str]) -> None:
        if not people or len(set(people)) != len(people):
            raise InvalidSplit("list each person once")
        self._people = people

    def shares(self, total: int) -> dict[str, int]:
        base, extra = divmod(total, len(self._people))
        return {person: base + (i < extra) for i, person in enumerate(self._people)}


class ExactSplit(SplitStrategy):
    def __init__(self, amounts: dict[str, int]) -> None:
        self._amounts = amounts

    def shares(self, total: int) -> dict[str, int]:
        return dict(self._amounts)  # Expense checks that they add up


class PercentSplit(SplitStrategy):
    def __init__(self, percents: dict[str, int]) -> None:
        if sum(percents.values()) != 100:
            raise InvalidSplit("percentages must add up to 100")
        self._percents = percents

    def shares(self, total: int) -> dict[str, int]:
        shares = {person: total * percent // 100 for person, percent in self._percents.items()}
        # Rounding down leaves a few paise: give them to those who lost most.
        leftover = total - sum(shares.values())
        by_loss = sorted(self._percents, key=lambda p: total * self._percents[p] % 100, reverse=True)
        for person in by_loss[:leftover]:
            shares[person] += 1
        return shares


@dataclass(frozen=True)
class Expense:
    description: str
    payer: str
    total: int
    shares: dict[str, int]

    def __post_init__(self) -> None:
        if self.total <= 0 or any(share < 0 for share in self.shares.values()):
            raise InvalidSplit("amounts must be positive")
        if sum(self.shares.values()) != self.total:  # the rule every split must keep
            raise InvalidSplit(f"shares add up to {sum(self.shares.values())}, not {self.total}")


@dataclass(frozen=True)
class Payment:
    source: str
    target: str
    amount: int

    def __str__(self) -> str:
        return f"{self.source} pays {self.target} {self.amount}"


class Group:
    def __init__(self, members: list[str]) -> None:
        self._members = set(members)
        self._balances: defaultdict[str, int] = defaultdict(int)
        self.expenses: list[Expense] = []

    def add_expense(self, description: str, payer: str, total: int, split: SplitStrategy) -> Expense:
        expense = Expense(description, payer, total, split.shares(total))
        strangers = ({payer} | expense.shares.keys()) - self._members
        if strangers:
            raise ValueError(f"not in this group: {sorted(strangers)}")
        self.expenses.append(expense)
        self._balances[payer] += total
        for person, share in expense.shares.items():
            self._balances[person] -= share
        return expense

    def settle(self, payment: Payment) -> None:
        if payment.amount <= 0 or not {payment.source, payment.target} <= self._members:
            raise ValueError("invalid payment")
        self._balances[payment.source] += payment.amount
        self._balances[payment.target] -= payment.amount

    def balances(self) -> dict[str, int]:
        return {person: amount for person, amount in self._balances.items() if amount}

    def simplify(self) -> list[Payment]:
        """Let the largest debtor pay the largest creditor, again and again."""
        debtors = [(amount, person) for person, amount in self._balances.items() if amount < 0]
        creditors = [(-amount, person) for person, amount in self._balances.items() if amount > 0]
        heapq.heapify(debtors)
        heapq.heapify(creditors)
        payments = []
        while debtors:
            debt, debtor = heapq.heappop(debtors)
            credit, creditor = heapq.heappop(creditors)
            amount = min(-debt, -credit)
            payments.append(Payment(debtor, creditor, amount))
            if debt + amount:
                heapq.heappush(debtors, (debt + amount, debtor))
            if credit + amount:
                heapq.heappush(creditors, (credit + amount, creditor))
        return payments


def main() -> None:
    group = Group(["asha", "ravi", "mira", "dev"])

    print("Demo 1: three ways to split, always adding up")
    for expense in (
        group.add_expense("taxi", "asha", 100, EqualSplit(["asha", "ravi", "mira"])),
        group.add_expense("dinner", "ravi", 1000, PercentSplit({"asha": 50, "ravi": 30, "dev": 20})),
        group.add_expense("tickets", "asha", 700, ExactSplit({"mira": 300, "dev": 400})),
    ):
        print(f"  {expense.description}: {expense.shares}")

    print("\nDemo 2: balances add up to zero")
    print(f"  {group.balances()}, sum {sum(group.balances().values())}")

    print("\nDemo 3: simplified payments")
    for payment in group.simplify():
        print(f"  {payment}")
        group.settle(payment)
    print(f"  after settling: {group.balances()}")

    print("\nDemo 4: a split that doesn't add up is refused")
    try:
        group.add_expense("lunch", "asha", 100, ExactSplit({"ravi": 60, "mira": 30}))
    except InvalidSplit as error:
        print(f"  {error}")


if __name__ == "__main__":
    main()

"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

from abc import ABC, abstractmethod
from collections import deque
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. Book mixes a title with its physical copies. There's one borrowed_by
#      and one due_day, so the second borrower overwrites the first.
#   2. give_back() can't tell which copy or member is returning, so it uses
#      the wrong due date.
#   3. Returning early gives a negative fine.
#   4. Only one reservation is remembered per book, and it's never used.
#   5. borrow() has a hidden side effect: it reserves when it fails.
#   Fix: separate Copy and Loan, as below.
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Copy:
    barcode: str
    isbn: str


@dataclass(frozen=True)
class Loan:
    copy: Copy
    member: str
    due_day: int


class Library:
    def __init__(self, copies: list[Copy]) -> None:
        self._available = list(copies)
        self._loans: dict[str, Loan] = {}

    def borrow(self, isbn: str, member: str, today: int) -> Loan:
        for copy in self._available:
            if copy.isbn == isbn:
                self._available.remove(copy)
                loan = self._loans[copy.barcode] = Loan(copy, member, today + 14)
                return loan
        raise LookupError(f"no copy of {isbn} available")

    def give_back(self, barcode: str, today: int) -> int:
        loan = self._loans.pop(barcode)
        self._available.append(loan.copy)
        return max(0, today - loan.due_day) * 5


# ---------------------------------------------------------------------------
# Exercise 2: a policy per member type
# ---------------------------------------------------------------------------
class FinePolicy(ABC):
    @abstractmethod
    def fine(self, days_late: int) -> int: ...


class NoFine(FinePolicy):
    def fine(self, days_late: int) -> int:
        return 0


@dataclass(frozen=True)
class PerDay(FinePolicy):
    rate: int
    maximum: int | None = None

    def fine(self, days_late: int) -> int:
        total = max(0, days_late) * self.rate
        return total if self.maximum is None else min(total, self.maximum)


@dataclass(frozen=True)
class MemberPolicy:
    max_loans: int
    days: int
    fines: FinePolicy


POLICIES = {
    "student": MemberPolicy(3, 14, PerDay(5)),
    "teacher": MemberPolicy(10, 60, NoFine()),
    "guest": MemberPolicy(1, 7, PerDay(5)),
}
POLICIES["child"] = MemberPolicy(2, 21, PerDay(1, maximum=20))  # the new type


class Member:
    def __init__(self, name: str, kind: str) -> None:
        self.name = name
        self.change_kind(kind)

    def change_kind(self, kind: str) -> None:
        if kind not in POLICIES:
            raise ValueError(f"unknown member type {kind!r}")
        self.policy = POLICIES[kind]


# ---------------------------------------------------------------------------
# Exercise 3: reservation desk for one title
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Hold:
    member: str
    barcode: str
    last_day: int


class ReservationDesk:
    HOLD_DAYS = 3

    def __init__(self) -> None:
        self._waiting: deque[str] = deque()
        self._holds: dict[str, Hold] = {}

    def reserve(self, member: str, today: int) -> int:
        self.advance(today)
        if member in self._waiting or member in self._holds:
            raise ValueError(f"{member} already has a reservation")
        self._waiting.append(member)
        return len(self._waiting)

    def copy_returned(self, barcode: str, today: int) -> Hold | None:
        self.advance(today)
        return self._hold_for_next(barcode, today)

    def _hold_for_next(self, barcode: str, from_day: int) -> Hold | None:
        if not self._waiting:
            return None
        hold = Hold(self._waiting.popleft(), barcode, from_day + self.HOLD_DAYS)
        self._holds[hold.member] = hold
        return hold

    def advance(self, today: int) -> list[str]:
        """Pass on expired holds. Returns the copies nobody wants any more."""
        released = []
        while expired := [hold for hold in self._holds.values() if hold.last_day < today]:
            hold = min(expired, key=lambda h: h.last_day)
            del self._holds[hold.member]
            # The next hold starts when this one ended, even if that was days ago.
            if self._hold_for_next(hold.barcode, hold.last_day) is None:
                released.append(hold.barcode)
        return released

    def collect(self, member: str, today: int) -> str:
        self.advance(today)
        if member not in self._holds:
            raise LookupError(f"nothing is held for {member}")
        return self._holds.pop(member).barcode

    def cancel(self, member: str, today: int) -> None:
        self.advance(today)
        if member in self._waiting:
            self._waiting.remove(member)
        elif member in self._holds:
            self._hold_for_next(self._holds.pop(member).barcode, today)
        else:
            raise LookupError(f"{member} has no reservation")


def main() -> None:
    print("Exercise 1: each copy has its own loan")
    library = Library([Copy("C1", "dune"), Copy("C2", "dune")])
    first = library.borrow("dune", "asha", today=0)
    second = library.borrow("dune", "ravi", today=10)
    assert library.give_back(first.copy.barcode, today=16) == 10
    assert library.give_back(second.copy.barcode, today=12) == 0
    print("  2 days late: 10, early: 0")

    print("\nExercise 2: policies")
    member = Member("asha", "student")
    assert (member.policy.max_loans, member.policy.fines.fine(2)) == (3, 10)
    member.change_kind("teacher")
    assert (member.policy.days, member.policy.fines.fine(2)) == (60, 0)
    print(f"  child, 50 days late: {POLICIES['child'].fines.fine(50)}")

    print("\nExercise 3: reservation desk")
    desk = ReservationDesk()
    assert [desk.reserve(name, today=0) for name in ("asha", "ravi", "mira")] == [1, 2, 3]
    print(f"  {desk.copy_returned('C1', today=1)}")
    # Asha has until day 4, then Ravi until day 7, then Mira until day 10.
    assert desk.collect("mira", today=9) == "C1"
    try:
        desk.collect("asha", today=9)
    except LookupError as error:
        print(f"  {error}")
    desk.reserve("dev", today=10)
    desk.copy_returned("C2", today=10)
    desk.cancel("dev", today=11)
    assert desk.copy_returned("C3", today=11) is None


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. Why Book, Copy and Loan?
   A book is information shared by all its copies. A copy is a physical item
   that can be lent or lost. A loan connects one copy with one member for a
   period. Merging them fails as soon as there are two copies or two loans.

2. A reserved book is returned?
   Close the loan and calculate the fine. Look at the queue for that title.
   If someone's waiting, hold this copy for them and tell them. Otherwise it
   goes back on the shelf.

3. Different member types?
   A policy object with the loan limit, the period and the fine rule. A
   member has a policy, so types are data, a member can change type, and no
   code asks what type someone is.

4. Search over a million books?
   An index from each word to the books that contain it, so a search looks up
   words instead of scanning. In production I'd use the database's full-text
   search or a search engine.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

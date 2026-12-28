"""Constructors & Access Modifiers in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

from datetime import date


# Demo 1 (Steps 1 and 2): one validating constructor, several ways in.
class Booking:
    def __init__(self, guest: str, start: date, nights: int) -> None:
        if nights <= 0:
            raise ValueError("nights must be positive")
        self.guest = guest
        self.start = start
        self.nights = nights

    @classmethod
    def from_dates(cls, guest: str, start: date, end: date) -> "Booking":
        return cls(guest, start, (end - start).days)

    @classmethod
    def from_dict(cls, data: dict) -> "Booking":
        return cls(data["guest"], date.fromisoformat(data["start"]), data["nights"])

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.guest!r}, {self.start}, nights={self.nights})"


class GroupBooking(Booking):
    """Inherits the class methods, which return a GroupBooking."""


# Demo 2 (Step 3): what each naming style does.
class Employee:
    def __init__(self) -> None:
        self.name = "Asha"       # public
        self._grade = "L4"       # protected or private by convention
        self.__salary = 100      # name-mangled


# Demo 3 (Going deeper): __new__ runs before __init__.
class Tracked:
    def __new__(cls, *args: object) -> "Tracked":
        print("  __new__ creates the object")
        return super().__new__(cls)

    def __init__(self, value: int) -> None:
        print("  __init__ fills it in")
        self.value = value


def main() -> None:
    print("Demo 1: every route goes through the same checks")
    start = date(2026, 1, 1)
    print(f"  {Booking.from_dates('Asha', start, date(2026, 1, 4))}")
    print(f"  {GroupBooking.from_dict({'guest': 'Team', 'start': '2026-02-01', 'nights': 2})}")
    try:
        Booking.from_dates("Ravi", start, start)
    except ValueError as error:
        print(f"  same-day booking: blocked ({error})")

    print("\nDemo 2: the names Python stores")
    print(f"  {list(vars(Employee()))}")

    print("\nDemo 3: two stages of creation")
    Tracked(5)


if __name__ == "__main__":
    main()

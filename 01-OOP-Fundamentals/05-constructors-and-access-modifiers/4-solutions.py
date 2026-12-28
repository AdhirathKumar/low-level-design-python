"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

import time
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. created=time.time() is evaluated once, when the class is defined, so
#      every session gets the same time.
#   2. roles=[] is one shared list.
#   3. __init__ calls setup(), which AdminSession overrides. It runs before
#      self.level exists, so AdminSession("asha") crashes.
#   4. guest() returns Session(...) instead of cls(...), so a subclass gets
#      the wrong type back.
#   Also: the caller's roles list is stored directly rather than copied.
# ---------------------------------------------------------------------------
class Session:
    def __init__(self, user: str, created: float | None = None, roles: list[str] | None = None) -> None:
        self.user = user
        self.created = time.time() if created is None else created
        self.roles = list(roles or [])

    @classmethod
    def guest(cls) -> "Session":
        return cls("guest")


class AdminSession(Session):
    def __init__(self, user: str, level: int = 10) -> None:
        super().__init__(user, roles=[f"admin-{level}"])
        self.level = level


# ---------------------------------------------------------------------------
# Exercise 2: one class per kind of report, named constructors on the base
# ---------------------------------------------------------------------------
class Report:
    def __init__(self, title: str) -> None:
        if type(self) is Report:
            raise TypeError("use Report.pdf(...) or Report.csv(...)")
        self.title = title

    @staticmethod
    def pdf(title: str, *, landscape: bool = False) -> "PdfReport":
        return PdfReport(title, landscape)

    @staticmethod
    def csv(title: str, *, delimiter: str = ",") -> "CsvReport":
        return CsvReport(title, delimiter)


class PdfReport(Report):
    def __init__(self, title: str, landscape: bool) -> None:
        super().__init__(title)
        self.landscape = landscape


class CsvReport(Report):
    def __init__(self, title: str, delimiter: str) -> None:
        super().__init__(title)
        self.delimiter = delimiter


# ---------------------------------------------------------------------------
# Exercise 3: IPv4
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class IPv4:
    a: int
    b: int
    c: int
    d: int

    def __post_init__(self) -> None:
        if any(not isinstance(n, int) or not 0 <= n <= 255 for n in self._parts):
            raise ValueError(f"each part must be an integer from 0 to 255: {self._parts}")

    @property
    def _parts(self) -> tuple[int, int, int, int]:
        return (self.a, self.b, self.c, self.d)

    @classmethod
    def parse(cls, text: str) -> "IPv4":
        parts = text.split(".")
        if len(parts) != 4:
            raise ValueError(f"not an IPv4 address: {text!r}")
        return cls(*(int(p) for p in parts))

    @classmethod
    def from_int(cls, value: int) -> "IPv4":
        if not 0 <= value < 2 ** 32:
            raise ValueError("value must fit in 32 bits")
        return cls(*value.to_bytes(4, "big"))

    def __str__(self) -> str:
        return ".".join(str(n) for n in self._parts)

    def __int__(self) -> int:
        return int.from_bytes(bytes(self._parts), "big")

    @property
    def is_private(self) -> bool:
        return (
            self.a == 10
            or (self.a == 172 and 16 <= self.b <= 31)
            or (self.a == 192 and self.b == 168)
        )


def main() -> None:
    print("Exercise 1: independent, valid sessions")
    first = Session("asha")
    first.roles.append("editor")
    time.sleep(0.05)
    second = Session("ravi")
    assert second.created > first.created and second.roles == []
    admin = AdminSession("mira")
    print(f"  {admin.roles}, guest type: {type(AdminSession.guest()).__name__}")

    print("\nExercise 2: named constructors")
    pdf, csv = Report.pdf("Sales", landscape=True), Report.csv("Sales")
    print(f"  {vars(pdf)} {vars(csv)}")
    try:
        Report("Sales")
    except TypeError as error:
        print(f"  Report('Sales'): blocked ({error})")

    print("\nExercise 3: IPv4")
    ip = IPv4.parse("192.168.1.10")
    assert ip == IPv4.from_int(3232235786) and int(ip) == 3232235786
    assert len({ip, IPv4(192, 168, 1, 10)}) == 1
    print(f"  {ip} private={ip.is_private}; 8.8.8.8 private={IPv4.parse('8.8.8.8').is_private}")
    for bad in ("1.2.3", "1.2.3.256"):
        try:
            IPv4.parse(bad)
        except ValueError as error:
            print(f"  {bad}: blocked ({error})")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. What replaces constructor overloading?
   Default and keyword arguments for small variations, and class methods with
   descriptive names for different sources, such as from_dict(). The names
   make calls clearer than overloads do, and they all go through one __init__.

2. How do the access modifiers map?
   Public is a plain name. Protected and private are both a single leading
   underscore, by convention. A double underscore triggers name mangling,
   which avoids clashes in subclasses but isn't real privacy.

3. __new__ vs __init__?
   __new__ creates and returns the object; __init__ receives it and sets it
   up. I'd only override __new__ to control creation itself, such as returning
   a cached object or subclassing an immutable type.

4. Why pass the client in?
   Tests can pass a fake, the client can be shared, and the class doesn't need
   connection settings. The constructor also stays fast and can't fail because
   of the network.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

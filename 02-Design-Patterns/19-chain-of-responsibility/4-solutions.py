"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

from collections.abc import Callable


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. then() returns self instead of the new level, so the second then()
#      replaces "agent" with "engineer". The agent is lost.
#   2. handle() doesn't stop after solving a ticket, so later levels solve it
#      again.
#   3. A ticket nobody can solve disappears silently.
#   Also: it prints instead of returning, which is hard to test.
# ---------------------------------------------------------------------------
class Unsolved(Exception):
    pass


class Level:
    def __init__(self, name: str, max_severity: int) -> None:
        self.name = name
        self._max_severity = max_severity
        self._next: Level | None = None

    def then(self, level: "Level") -> "Level":
        self._next = level
        return level

    def handle(self, severity: int) -> str:
        if severity <= self._max_severity:
            return f"{self.name} solved it"
        if self._next is None:
            raise Unsolved(f"nobody handles severity {severity}")
        return self._next.handle(severity)


def build() -> Level:
    first = Level("bot", 1)
    first.then(Level("agent", 3)).then(Level("engineer", 5))
    return first


# ---------------------------------------------------------------------------
# Exercise 2: a list of checks
# ---------------------------------------------------------------------------
Form = dict[str, str]
Check = Callable[[Form], str | None]


def valid_email(form: Form) -> str | None:
    return None if "@" in form.get("email", "") else "invalid email"


def long_password(form: Form) -> str | None:
    return None if len(form.get("password", "")) >= 8 else "password too short"


def not_taken(existing: set[str]) -> Check:
    return lambda form: "email taken" if form.get("email") in existing else None


class Registration:
    def __init__(self, existing: set[str]) -> None:
        self._existing = existing
        self._checks: list[Check] = [valid_email, long_password, not_taken(existing)]

    def register(self, form: Form) -> str:
        for check in self._checks:
            if (error := check(form)) is not None:
                return error
        self._existing.add(form["email"])
        return "ok"

    def all_errors(self, form: Form) -> list[str]:
        return [error for check in self._checks if (error := check(form)) is not None]


# ---------------------------------------------------------------------------
# Exercise 3: cash dispenser. Planning and paying out are separate steps, so a
# failed withdrawal changes nothing.
# ---------------------------------------------------------------------------
class CannotDispense(Exception):
    pass


class NoteDispenser:
    def __init__(self, value: int, count: int, next_dispenser: "NoteDispenser | None" = None) -> None:
        self.value = value
        self.count = count
        self._next = next_dispenser

    def plan(self, amount: int) -> dict[int, int]:
        notes = min(amount // self.value, self.count)
        rest = amount - notes * self.value
        mine = {self.value: notes} if notes else {}
        if rest == 0:
            return mine
        if self._next is None:
            raise CannotDispense(f"{rest} left over")
        return mine | self._next.plan(rest)

    def pay_out(self, plan: dict[int, int]) -> None:
        self.count -= plan.get(self.value, 0)
        if self._next is not None:
            self._next.pay_out(plan)


class ATM:
    def __init__(self, notes: dict[int, int]) -> None:
        if not notes:
            raise ValueError("an ATM needs at least one kind of note")
        chain: NoteDispenser | None = None
        for value in sorted(notes):  # smallest first, so the largest ends up in front
            chain = NoteDispenser(value, notes[value], chain)
        self._chain = chain

    def withdraw(self, amount: int) -> dict[int, int]:
        if amount <= 0:
            raise ValueError("amount must be positive")
        plan = self._chain.plan(amount)
        self._chain.pay_out(plan)
        return plan


def main() -> None:
    print("Exercise 1: one level solves each ticket")
    desk = build()
    for severity in (1, 3, 5, 9):
        try:
            print(f"  severity {severity}: {desk.handle(severity)}")
        except Unsolved as error:
            print(f"  {error}")

    print("\nExercise 2: checks in order")
    registration = Registration(existing={"a@example.com"})
    bad = {"email": "a@example.com", "password": "short"}
    assert registration.register(bad) == "password too short"
    assert registration.all_errors(bad) == ["password too short", "email taken"]
    assert registration.register({"email": "b@example.com", "password": "longenough"}) == "ok"
    print(f"  {registration.all_errors({})}")

    print("\nExercise 3: ATM")
    atm = ATM({2000: 2, 500: 10, 100: 5})
    assert atm.withdraw(4600) == {2000: 2, 500: 1, 100: 1}
    for amount in (2000, 150):
        try:
            print(f"  {amount}: {atm.withdraw(amount)}")
        except CannotDispense as error:
            print(f"  {amount}: can't dispense ({error})")
    assert atm.withdraw(400) == {100: 4}


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. What is it, and where do you use it already?
   A request goes through handlers in order, and each decides whether to
   handle, pass on or stop it. FastAPI dependencies for auth and middleware
   are chains.

2. What if no handler accepts it?
   It has to be a decision, not an accident. I'd raise a clear error, or put
   a default handler at the end that always accepts.

3. How does it differ from Decorator?
   A decorator adds something and normally always calls the inner object. A
   chain handler can stop the request, and handlers usually represent
   alternatives or checks, not added features.

4. Why might a list be better?
   The order is visible in one place, it's easy to reorder and test, and
   there are no links to wire wrongly. Linked handlers are useful when each
   one needs to act after the rest has run.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

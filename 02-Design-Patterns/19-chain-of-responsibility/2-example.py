"""Chain of Responsibility in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

from abc import ABC, abstractmethod
from collections.abc import Callable
from functools import partial


# Demo 1 (Steps 1 to 3): first match wins.
class Approver(ABC):
    def __init__(self, next_approver: "Approver | None" = None) -> None:
        self._next = next_approver

    def handle(self, amount: int) -> str:
        if self.can_approve(amount):
            return f"approved by {type(self).__name__}"
        if self._next is None:
            return "nobody can approve this"
        return self._next.handle(amount)

    @abstractmethod
    def can_approve(self, amount: int) -> bool: ...


class TeamLead(Approver):
    def can_approve(self, amount: int) -> bool:
        return amount <= 1_000


class Manager(Approver):
    def can_approve(self, amount: int) -> bool:
        return amount <= 10_000


class Director(Approver):
    def can_approve(self, amount: int) -> bool:
        return amount <= 100_000


# Demo 2 (Going deeper): middleware runs code on both sides.
Request = dict[str, str]
Next = Callable[[Request], str]
Middleware = Callable[[Request, Next], str]


def logging(request: Request, call_next: Next) -> str:
    print(f"  -> {request['path']}")
    response = call_next(request)
    print(f"  <- {response}")
    return response


def authenticate(request: Request, call_next: Next) -> str:
    if "user" not in request:
        return "401"  # stops here: the route never runs
    return call_next(request)


def route(request: Request) -> str:
    return f"200 hello {request['user']}"


def build(middleware: list[Middleware], endpoint: Next) -> Next:
    for layer in reversed(middleware):  # so that the first one is outermost
        endpoint = partial(layer, call_next=endpoint)
    return endpoint


def main() -> None:
    print("Demo 1: each request finds its approver")
    chain = TeamLead(Manager(Director()))
    for amount in (500, 5_000, 1_000_000):
        print(f"  {amount}: {chain.handle(amount)}")

    print("\nDemo 2: middleware")
    app = build([logging, authenticate], route)
    app({"path": "/me", "user": "asha"})
    app({"path": "/me"})


if __name__ == "__main__":
    main()

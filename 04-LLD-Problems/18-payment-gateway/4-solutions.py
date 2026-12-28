"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

import threading
from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. `except Exception` treats a timeout as a failure and charges the next
#      provider: the customer pays twice.
#   2. No idempotency: calling pay() again charges again.
#   3. webhook() accepts any status at any time, so an old "pending" replaces
#      "paid". It also doesn't check who sent it.
#   4. refund() doesn't check the amount or earlier refunds, so more than the
#      payment can be paid back.
#   5. A declined card is tried again with every other provider.
#   6. Failed payments aren't stored, so nobody can look into them.
# ---------------------------------------------------------------------------
class Declined(Exception):
    pass


class Unreachable(Exception):
    pass


class Unknown(Exception):
    """A timeout: it may have worked."""


class Payments:
    # A status can only be replaced by one with a higher rank.
    RANK = {"pending": 0, "paid": 1, "failed": 1}

    def __init__(self, providers: list) -> None:
        self._providers = providers
        self._payments: dict[str, dict] = {}
        self._lock = threading.Lock()

    def pay(self, order_id: str, amount: int) -> str:
        with self._lock:
            if order_id in self._payments:
                return self._payments[order_id]["status"]
            payment = {"amount": amount, "status": "pending", "provider": None, "refunded": 0}
            self._payments[order_id] = payment
        payment["status"] = self._charge(payment)
        return payment["status"]

    def _charge(self, payment: dict) -> str:
        for provider in self._providers:
            payment["provider"] = provider
            try:
                provider.charge(payment["amount"])
            except Unreachable:
                continue
            except Declined:
                return "failed"
            except Unknown:
                return "pending"
            return "paid"
        return "failed"

    def webhook(self, order_id: str, status: str) -> None:
        payment = self._payments[order_id]
        if self.RANK[status] > self.RANK[payment["status"]]:
            payment["status"] = status

    def refund(self, order_id: str, amount: int) -> None:
        with self._lock:
            payment = self._payments[order_id]
            if payment["status"] != "paid" or not 0 < amount <= payment["amount"] - payment["refunded"]:
                raise ValueError(f"can't refund {amount}")
            payment["provider"].refund(amount)
            payment["refunded"] += amount


# ---------------------------------------------------------------------------
# Exercise 2: providers describe themselves, strategies put them in order
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Request:
    method: str
    amount: int
    country: str = "IN"


@dataclass(frozen=True)
class ProviderInfo:
    name: str
    methods: frozenset[str]
    countries: frozenset[str] | None  # None: everywhere
    percent: float
    fixed: int

    def supports(self, request: Request) -> bool:
        return request.method in self.methods and (self.countries is None or request.country in self.countries)

    def fee(self, amount: int) -> float:
        return amount * self.percent / 100 + self.fixed


INDIA = frozenset({"IN"})
PROVIDERS = [
    ProviderInfo("stripe", frozenset({"card"}), None, percent=2.9, fixed=0),
    ProviderInfo("razorpay", frozenset({"card", "upi"}), INDIA, percent=2.0, fixed=300),
    ProviderInfo("paytm", frozenset({"upi"}), INDIA, percent=1.5, fixed=100),
]


class Selection(ABC):
    def choose(self, request: Request, down: set[str]) -> list[str]:
        usable = [p for p in PROVIDERS if p.name not in down and p.supports(request)]
        return self.order(request, usable)

    @abstractmethod
    def order(self, request: Request, usable: list[ProviderInfo]) -> list[str]: ...


class Cheapest(Selection):
    def order(self, request: Request, usable: list[ProviderInfo]) -> list[str]:
        return [p.name for p in sorted(usable, key=lambda p: p.fee(request.amount))]


class Preferred(Selection):
    def __init__(self, rules: list[tuple[Callable[[Request], bool], list[str]]]) -> None:
        self._rules = rules

    def order(self, request: Request, usable: list[ProviderInfo]) -> list[str]:
        names = {p.name for p in usable}
        for matches, preferred in self._rules:
            if matches(request):
                return [name for name in preferred if name in names]
        return []


ORIGINAL_RULES = Preferred([
    (lambda r: r.method == "upi", ["razorpay", "paytm"]),
    (lambda r: r.country != "IN", ["stripe"]),
    (lambda r: r.amount > 100_000, ["stripe", "razorpay"]),
    (lambda r: True, ["razorpay", "stripe"]),
])


# ---------------------------------------------------------------------------
# Exercise 3: circuit breaker
# ---------------------------------------------------------------------------
class CircuitOpen(Exception):
    pass


class State(Enum):
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half open"


class CircuitBreaker:
    def __init__(self, max_failures: int = 3, wait: float = 30, ignore: tuple[type[Exception], ...] = ()) -> None:
        self._max_failures = max_failures
        self._wait = wait
        self._ignore = ignore
        self._failures = 0
        self._opened_at = 0.0
        self._lock = threading.Lock()
        self.state = State.CLOSED

    def call(self, action: Callable[[], object], now: float) -> object:
        self._before(now)
        try:
            result = action()  # not under the lock: it may be slow
        except self._ignore:
            self._succeeded()  # the provider answered, so it's working
            raise
        except Exception:
            self._failed(now)
            raise
        self._succeeded()
        return result

    def _before(self, now: float) -> None:
        with self._lock:
            if self.state is State.OPEN and now >= self._opened_at + self._wait:
                self.state = State.HALF_OPEN  # this caller makes the test call
            elif self.state is not State.CLOSED:
                raise CircuitOpen

    def _succeeded(self) -> None:
        with self._lock:
            self.state, self._failures = State.CLOSED, 0

    def _failed(self, now: float) -> None:
        with self._lock:
            self._failures += 1
            if self.state is State.HALF_OPEN or self._failures >= self._max_failures:
                self.state, self._opened_at = State.OPEN, now


class FakeProvider:
    def __init__(self, error: Exception | None = None, charged_anyway: bool = False) -> None:
        self.error, self.charged_anyway, self.total = error, charged_anyway, 0

    def charge(self, amount: int) -> None:
        if self.error is None or self.charged_anyway:
            self.total += amount
        if self.error is not None:
            raise self.error

    def refund(self, amount: int) -> None:
        self.total -= amount


def main() -> None:
    print("Exercise 1: never charged twice")
    slow, backup = FakeProvider(Unknown(), charged_anyway=True), FakeProvider()
    payments = Payments([slow, backup])
    assert payments.pay("o1", 100) == payments.pay("o1", 100) == "pending"
    assert slow.total == 100 and backup.total == 0
    payments.webhook("o1", "paid")
    payments.webhook("o1", "pending")
    payments.refund("o1", 60)
    try:
        payments.refund("o1", 60)
    except ValueError as error:
        print(f"  {error}")
    assert Payments([FakeProvider(Unreachable()), backup]).pay("o2", 50) == "paid" and backup.total == 50

    print("\nExercise 2: provider selection")
    cases = [
        (Request("upi", 100), set(), "razorpay"), (Request("upi", 100), {"razorpay"}, "paytm"),
        (Request("card", 100, "UK"), set(), "stripe"), (Request("card", 200_000), set(), "stripe"),
        (Request("card", 200_000), {"stripe"}, "razorpay"), (Request("card", 100), {"razorpay"}, "stripe"),
    ]
    for request, down, expected in cases:
        assert ORIGINAL_RULES.choose(request, down)[0] == expected
    assert ORIGINAL_RULES.choose(Request("card", 100, "UK"), {"stripe"}) == []
    print(f"  cheapest for a small card payment: {Cheapest().choose(Request('card', 1000), set())}")
    print(f"  cheapest for a large one:          {Cheapest().choose(Request('card', 100_000), set())}")

    print("\nExercise 3: circuit breaker")
    breaker, provider = CircuitBreaker(ignore=(Declined,)), FakeProvider(Unreachable())

    def attempt(now: float) -> str:
        try:
            breaker.call(lambda: provider.charge(1), now)
            return "ok"
        except (Unreachable, Declined, CircuitOpen) as error:
            return type(error).__name__

    print(f"  {[attempt(now) for now in (0, 1, 2, 3, 31)]}, now {breaker.state.value}")
    print(f"  test call at 32: {attempt(32)}, at 61: {attempt(61)}")
    provider.error = None
    assert attempt(62) == "ok" and breaker.state is State.CLOSED
    provider.error = Declined()
    assert [attempt(70) for _ in range(5)] == ["Declined"] * 5 and breaker.state is State.CLOSED

    def nested() -> str:  # a second call while the test call is running
        return attempt(200)

    provider.error = Unreachable()
    for now in (100, 101, 102):
        attempt(now)
    assert breaker.call(nested, now=150) == "CircuitOpen"
    print("  while the test call runs, others are refused")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. What is an idempotency key?
   A unique id for one attempt to pay, created by the client and sent with
   each retry. The server stores it with the payment. The same key again
   returns the first result, so a retry never causes a second charge.

2. No answer within 10 seconds?
   I don't know whether the customer was charged, so the payment stays
   pending. I don't try another provider. A webhook or a status request
   later gives the answer, and the customer sees "we're checking".

3. What can go wrong with webhooks?
   They can come twice, in the wrong order, late or never, and anyone can
   call the URL. So I check the signature, accept only valid changes of
   state, and ask the provider about payments that stay open.

4. Which patterns?
   Adapter for each provider, Strategy for choosing one, State for the
   payment and the circuit breaker, and a Facade for the service. The
   breaker wraps a provider like a Proxy.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

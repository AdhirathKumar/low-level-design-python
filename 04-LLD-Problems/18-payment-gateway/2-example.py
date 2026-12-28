"""Payment Gateway in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

import hashlib
import hmac
import itertools
import threading
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum


class PaymentError(Exception):
    pass


class Declined(PaymentError):
    """The provider said no."""


class Unreachable(PaymentError):
    """The request never arrived, so trying elsewhere is safe."""


class Timeout(PaymentError):
    """No answer. The customer may have been charged."""


class Status(Enum):
    CREATED = "created"
    PENDING = "pending"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    REFUNDED = "refunded"


_ALLOWED = {
    Status.CREATED: {Status.PENDING, Status.FAILED},
    Status.PENDING: {Status.SUCCEEDED, Status.FAILED},
    Status.SUCCEEDED: {Status.REFUNDED},
    Status.FAILED: set(),
    Status.REFUNDED: set(),
}


@dataclass
class Payment:
    payment_id: str
    order_id: str
    amount: int  # paise
    status: Status = Status.CREATED
    provider: str | None = None
    refunded: int = 0
    history: list[Status] = field(default_factory=lambda: [Status.CREATED])

    def move_to(self, status: Status) -> bool:
        """Returns False if the step isn't allowed from here."""
        if status not in _ALLOWED[self.status]:
            return False
        self.status = status
        self.history.append(status)
        return True

    def add_refund(self, amount: int) -> None:
        self.refunded += amount
        if self.refunded == self.amount:
            self.move_to(Status.REFUNDED)


class Provider(ABC):
    name: str

    @abstractmethod
    def charge(self, payment_id: str, amount: int) -> None:
        """Raises Declined, Unreachable or Timeout."""

    @abstractmethod
    def refund(self, payment_id: str, amount: int) -> None: ...

    @abstractmethod
    def succeeded(self, payment_id: str) -> bool: ...


class FakeProvider(Provider):
    """In real life: an adapter around the provider's client library."""

    def __init__(self, name: str) -> None:
        self.name = name
        self.problem: PaymentError | None = None
        self.charges: dict[str, int] = {}

    def charge(self, payment_id: str, amount: int) -> None:
        if isinstance(self.problem, (Unreachable, Declined)):
            raise self.problem
        self.charges[payment_id] = amount
        if self.problem is not None:  # a timeout: charged, but we don't hear about it
            raise self.problem

    def refund(self, payment_id: str, amount: int) -> None:
        self.charges[payment_id] -= amount

    def succeeded(self, payment_id: str) -> bool:
        return payment_id in self.charges


class PaymentService:
    def __init__(self, providers: list[Provider], webhook_secret: bytes) -> None:
        self._providers = {provider.name: provider for provider in providers}  # in order of preference
        self._secret = webhook_secret
        self._payments: dict[str, Payment] = {}
        self._by_key: dict[str, Payment] = {}
        self._ids = itertools.count(1)
        self._lock = threading.Lock()

    def pay(self, idempotency_key: str, order_id: str, amount: int) -> Payment:
        if amount <= 0:
            raise ValueError("amount must be positive")
        with self._lock:  # find or create: one step
            existing = self._by_key.get(idempotency_key)
            if existing is not None:
                if (existing.order_id, existing.amount) != (order_id, amount):
                    raise PaymentError("this key was used for a different payment")
                return existing
            payment = Payment(f"p{next(self._ids)}", order_id, amount)
            self._payments[payment.payment_id] = self._by_key[idempotency_key] = payment
        self._send(payment)  # slow, so it's outside the lock
        return payment

    def _send(self, payment: Payment) -> None:
        for provider in self._providers.values():
            payment.provider = provider.name
            try:
                provider.charge(payment.payment_id, payment.amount)
            except Unreachable:
                continue  # nothing happened there: the next one may try
            except Declined:
                payment.move_to(Status.FAILED)
                return
            except Timeout:
                payment.move_to(Status.PENDING)  # never switch providers now
                return
            payment.move_to(Status.PENDING)
            payment.move_to(Status.SUCCEEDED)
            return
        payment.move_to(Status.FAILED)

    def sign(self, body: str) -> str:
        return hmac.new(self._secret, body.encode(), hashlib.sha256).hexdigest()

    def webhook(self, body: str, signature: str) -> bool:
        """body is '<payment id>:<status>'. Returns whether anything changed."""
        if not hmac.compare_digest(self.sign(body), signature):
            raise PaymentError("invalid signature")
        payment_id, _, status = body.partition(":")
        with self._lock:
            return self._payments[payment_id].move_to(Status(status))

    def reconcile(self) -> None:
        """Run regularly: ask about payments that are still open."""
        for payment in [p for p in self._payments.values() if p.status is Status.PENDING]:
            found = self._providers[payment.provider].succeeded(payment.payment_id)
            with self._lock:
                payment.move_to(Status.SUCCEEDED if found else Status.FAILED)

    def refund(self, payment_id: str, amount: int) -> None:
        with self._lock:
            payment = self._payments[payment_id]
            if payment.status is not Status.SUCCEEDED or not 0 < amount <= payment.amount - payment.refunded:
                raise PaymentError(f"can't refund {amount}")
            self._providers[payment.provider].refund(payment_id, amount)
            payment.add_refund(amount)


def main() -> None:
    first, second = FakeProvider("stripe"), FakeProvider("razorpay")
    service = PaymentService([first, second], webhook_secret=b"test-secret")

    print("Demo 1: the same request twice, one charge")
    payment = service.pay("key-1", "order-1", 500)
    again = service.pay("key-1", "order-1", 500)
    print(f"  same payment: {payment is again}, {payment.status.value}, charges: {first.charges}")

    print("\nDemo 2: not reachable, so the other provider is used")
    first.problem = Unreachable()
    print(f"  {service.pay('key-2', 'order-2', 300).provider}")

    print("\nDemo 3: a timeout stays pending until we know more")
    first.problem = Timeout()
    unclear = service.pay("key-3", "order-3", 200)
    print(f"  {unclear.status.value}; razorpay wasn't asked: {'p3' not in second.charges}")
    body = "p3:succeeded"
    print(f"  webhook changed something: {service.webhook(body, service.sign(body))}")
    print(f"  the same webhook again:    {service.webhook(body, service.sign(body))}")
    try:
        service.webhook(body, "forged")
    except PaymentError as error:
        print(f"  {error}")

    print("\nDemo 4: refunds in parts")
    service.refund("p1", 200)
    for amount in (400, 300):
        try:
            service.refund("p1", amount)
            print(f"  refund {amount}: {payment.status.value}")
        except PaymentError as error:
            print(f"  {error}")


if __name__ == "__main__":
    main()

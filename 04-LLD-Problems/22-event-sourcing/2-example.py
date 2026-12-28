"""Event Sourcing Model in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

import threading
from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass, replace


class AccountError(Exception):
    pass


class ConcurrencyError(Exception):
    pass


# Events: immutable, and named in the past tense.
@dataclass(frozen=True)
class Event:
    day: int


@dataclass(frozen=True)
class AccountOpened(Event):
    owner: str


@dataclass(frozen=True)
class MoneyDeposited(Event):
    amount: int


@dataclass(frozen=True)
class MoneyWithdrawn(Event):
    amount: int


@dataclass(frozen=True)
class AccountState:
    """Immutable, so a snapshot is simply a reference to it."""

    owner: str | None = None
    balance: int = 0
    version: int = 0


def apply(state: AccountState, event: Event) -> AccountState:
    """Never refuses: the event has already happened."""
    state = replace(state, version=state.version + 1)
    match event:
        case AccountOpened(owner=owner):
            return replace(state, owner=owner)
        case MoneyDeposited(amount=amount):
            return replace(state, balance=state.balance + amount)
        case MoneyWithdrawn(amount=amount):
            return replace(state, balance=state.balance - amount)
        case _:
            raise TypeError(f"unknown event {event!r}")


class Account:
    """Checks the rules and records new events."""

    def __init__(self, state: AccountState | None = None) -> None:
        self.state = state or AccountState()
        self.loaded_version = self.state.version
        self.new_events: list[Event] = []

    def _record(self, event: Event) -> None:
        self.state = apply(self.state, event)
        self.new_events.append(event)

    def open(self, owner: str, day: int) -> None:
        if self.state.owner is not None:
            raise AccountError("already open")
        self._record(AccountOpened(day, owner))

    def deposit(self, amount: int, day: int) -> None:
        self._check(amount)
        self._record(MoneyDeposited(day, amount))

    def withdraw(self, amount: int, day: int) -> None:
        self._check(amount)
        if amount > self.state.balance:
            raise AccountError("insufficient funds")
        self._record(MoneyWithdrawn(day, amount))

    def _check(self, amount: int) -> None:
        if self.state.owner is None:
            raise AccountError("open the account first")
        if amount <= 0:
            raise AccountError("amount must be positive")


class EventStore:
    def __init__(self) -> None:
        self._streams: defaultdict[str, list[Event]] = defaultdict(list)
        self._subscribers: list[Callable[[str, Event], None]] = []
        self._lock = threading.Lock()

    def subscribe(self, subscriber: Callable[[str, Event], None]) -> None:
        self._subscribers.append(subscriber)

    def append(self, stream_id: str, events: list[Event], expected_version: int) -> None:
        with self._lock:
            stream = self._streams[stream_id]
            if len(stream) != expected_version:
                raise ConcurrencyError(f"expected version {expected_version}, found {len(stream)}")
            stream.extend(events)
            for event in events:  # in order, so projections stay correct
                for subscriber in self._subscribers:
                    subscriber(stream_id, event)

    def read(self, stream_id: str, after: int = 0) -> tuple[Event, ...]:
        return tuple(self._streams.get(stream_id, ())[after:])


class AccountRepository:
    SNAPSHOT_EVERY = 100

    def __init__(self, store: EventStore) -> None:
        self._store = store
        self._snapshots: dict[str, AccountState] = {}
        self.replayed = 0

    def load(self, account_id: str) -> Account:
        state = self._snapshots.get(account_id, AccountState())
        for event in self._store.read(account_id, after=state.version):
            state = apply(state, event)
            self.replayed += 1
        return Account(state)

    def save(self, account_id: str, account: Account) -> None:
        self._store.append(account_id, account.new_events, account.loaded_version)
        if account.state.version // self.SNAPSHOT_EVERY > account.loaded_version // self.SNAPSHOT_EVERY:
            self._snapshots[account_id] = account.state
        account.new_events, account.loaded_version = [], account.state.version

    def balance_on(self, account_id: str, day: int) -> int:
        state = AccountState()
        for event in self._store.read(account_id):
            if event.day <= day:
                state = apply(state, event)
        return state.balance


class BalanceTable:
    """A projection: answers questions about all accounts."""

    def __init__(self) -> None:
        self.balances: defaultdict[str, int] = defaultdict(int)

    def __call__(self, account_id: str, event: Event) -> None:
        match event:
            case MoneyDeposited(amount=amount):
                self.balances[account_id] += amount
            case MoneyWithdrawn(amount=amount):
                self.balances[account_id] -= amount


def main() -> None:
    store, table = EventStore(), BalanceTable()
    store.subscribe(table)
    accounts = AccountRepository(store)

    print("Demo 1: the state comes from the events")
    account = accounts.load("acc-1")
    account.open("Asha", day=1)
    account.deposit(100, day=2)
    account.withdraw(30, day=5)
    accounts.save("acc-1", account)
    for event in store.read("acc-1"):
        print(f"  {event}")
    print(f"  balance now {accounts.load('acc-1').state.balance}, on day 3 {accounts.balance_on('acc-1', 3)}")

    print("\nDemo 2: two people change the same version")
    first, second = accounts.load("acc-1"), accounts.load("acc-1")
    first.withdraw(70, day=6)
    second.withdraw(70, day=6)
    accounts.save("acc-1", first)
    try:
        accounts.save("acc-1", second)
    except ConcurrencyError as error:
        print(f"  {error}")
    try:
        accounts.load("acc-1").withdraw(70, day=6)
    except AccountError as error:
        print(f"  loaded again: {error}")

    print("\nDemo 3: snapshots")
    busy = accounts.load("acc-2")
    busy.open("Ravi", day=1)
    for _ in range(1000):
        busy.deposit(1, day=1)
    accounts.save("acc-2", busy)
    accounts.replayed = 0
    print(f"  balance {accounts.load('acc-2').state.balance}, events replayed: {accounts.replayed}")

    print("\nDemo 4: a projection answers questions about all accounts")
    print(f"  more than 500: {[name for name, balance in table.balances.items() if balance > 500]}")


if __name__ == "__main__":
    main()

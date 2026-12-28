"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

import json
from abc import ABC, abstractmethod
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   S: WorkerManager schedules work, calculates pay, stores rows and builds
#      HTML. Split those into separate classes.
#   O: pay() needs an edit for every new kind, and an unknown kind crashes
#      with UnboundLocalError. Use a PayPolicy class per kind.
#   L: Robot.eat() raises, so a Robot can't be used as a Worker, and
#      run_day() crashes.
#   I: Worker forces eat() on everything that works. Split Workable and
#      Eater.
#   D: WorkerManager creates MySQL itself. Pass a store in.
# ---------------------------------------------------------------------------
class Workable(ABC):
    @abstractmethod
    def work(self) -> str: ...


class Eater(ABC):
    @abstractmethod
    def eat(self) -> str: ...


class Human(Workable, Eater):
    def work(self) -> str:
        return "working"

    def eat(self) -> str:
        return "eating"


class Robot(Workable):
    def work(self) -> str:
        return "working"


class PayPolicy(ABC):
    @abstractmethod
    def amount(self) -> int: ...


class Hourly(PayPolicy):
    def __init__(self, hours: int, rate: int) -> None:
        self._hours, self._rate = hours, rate

    def amount(self) -> int:
        return self._hours * self._rate


class PaymentStore(ABC):
    @abstractmethod
    def add(self, amount: int) -> None: ...


class MemoryStore(PaymentStore):
    def __init__(self) -> None:
        self.rows: list[int] = []

    def add(self, amount: int) -> None:
        self.rows.append(amount)


class Payroll:
    def __init__(self, store: PaymentStore) -> None:
        self._store = store

    def pay(self, policy: PayPolicy) -> int:
        amount = policy.amount()
        self._store.add(amount)
        return amount


def run_day(workers: list[Workable]) -> list[str]:
    return [worker.work() for worker in workers]


# ---------------------------------------------------------------------------
# Exercise 2: filter, format, write
# ---------------------------------------------------------------------------
class Formatter(ABC):
    @abstractmethod
    def format(self, users: list[dict]) -> str: ...


class JsonFormatter(Formatter):
    def format(self, users: list[dict]) -> str:
        return json.dumps(users)


class CsvFormatter(Formatter):
    def format(self, users: list[dict]) -> str:
        return "\n".join(f"{u['name']},{u['email']}" for u in users)


class Writer(ABC):
    @abstractmethod
    def write(self, text: str) -> None: ...


class FileWriter(Writer):
    def __init__(self, path: str) -> None:
        self._path = path

    def write(self, text: str) -> None:
        with open(self._path, "w", encoding="utf-8") as file:
            file.write(text)


class MemoryWriter(Writer):
    def __init__(self) -> None:
        self.text = ""

    def write(self, text: str) -> None:
        self.text = text


def active_users(users: list[dict]) -> list[dict]:
    return [u for u in users if u["active"]]


class UserExporter:
    def __init__(self, formatter: Formatter, writer: Writer) -> None:
        self._formatter = formatter
        self._writer = writer

    def export(self, users: list[dict]) -> None:
        self._writer.write(self._formatter.format(active_users(users)))


# ---------------------------------------------------------------------------
# Exercise 3: alert rules and channels
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Alert:
    level: int
    message: str

    def __post_init__(self) -> None:
        if not 1 <= self.level <= 5:
            raise ValueError("level must be from 1 to 5")


class Rule(ABC):
    @abstractmethod
    def matches(self, alert: Alert) -> bool: ...


class MinLevel(Rule):
    def __init__(self, level: int) -> None:
        self._level = level

    def matches(self, alert: Alert) -> bool:
        return alert.level >= self._level


class Contains(Rule):
    def __init__(self, text: str) -> None:
        self._text = text

    def matches(self, alert: Alert) -> bool:
        return self._text in alert.message


class Channel(ABC):
    @abstractmethod
    def send(self, message: str) -> None: ...


class ListChannel(Channel):
    def __init__(self) -> None:
        self.messages: list[str] = []

    def send(self, message: str) -> None:
        self.messages.append(message)


class AlertRouter:
    def __init__(self, routes: list[tuple[Rule, Channel]]) -> None:
        self._routes = list(routes)

    def route(self, alert: Alert) -> int:
        channels = [channel for rule, channel in self._routes if rule.matches(alert)]
        for channel in channels:
            channel.send(alert.message)
        return len(channels)


class AllOf(Rule):  # added last: nothing above was edited
    def __init__(self, rules: list[Rule]) -> None:
        self._rules = list(rules)

    def matches(self, alert: Alert) -> bool:
        return all(rule.matches(alert) for rule in self._rules)


def main() -> None:
    print("Exercise 1: humans and robots, pay through a policy")
    store = MemoryStore()
    print(f"  {run_day([Human(), Robot()])}, paid {Payroll(store).pay(Hourly(8, 100))}")
    assert store.rows == [800]

    print("\nExercise 2: export without touching the disk")
    users = [
        {"name": "Asha", "email": "a@example.com", "active": True},
        {"name": "Ravi", "email": "r@example.com", "active": False},
    ]
    writer = MemoryWriter()
    UserExporter(CsvFormatter(), writer).export(users)
    assert writer.text == "Asha,a@example.com"
    print(f"  {writer.text}")

    print("\nExercise 3: alert routing")
    pager, inbox = ListChannel(), ListChannel()
    router = AlertRouter([
        (AllOf([MinLevel(4), Contains("db")]), pager),
        (MinLevel(1), inbox),
    ])
    assert router.route(Alert(5, "db down")) == 2
    assert router.route(Alert(5, "disk full")) == 1
    print(f"  pager={pager.messages} inbox={inbox.messages}")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. What does single responsibility mean?
   One reason to change: one group of people or one kind of requirement can
   ask for edits. A class can have several methods if they all serve the same
   purpose. A repository with save, find and delete has one responsibility.

2. Liskov, with another example?
   A Cache interface promises that get() returns None for a missing key. If a
   Redis version raises KeyError instead, callers written for the interface
   crash. It has the right method names but breaks the promise, so it isn't a
   valid substitute.

3. Injection vs inversion?
   Injection is a technique: dependencies arrive through the constructor.
   Inversion is a design choice: high-level code and low-level code both
   depend on an interface. Injection is the usual way to achieve inversion.

4. When can SOLID make code worse?
   When it's applied before there's a reason. Interfaces with one
   implementation and tiny classes add files to read and hide simple logic.
   I'd wait for the second case, or a clear sign that change is coming.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

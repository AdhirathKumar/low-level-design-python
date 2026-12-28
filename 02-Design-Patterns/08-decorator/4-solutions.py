"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

import functools
from abc import ABC, abstractmethod
from collections.abc import Callable


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. cached ignores keyword arguments in its key, so price("pen", "USD" by
#      keyword) returns the INR price.
#   2. retry never returns the function's result: divide(6, 3) is None.
#   3. retry catches every exception, including bugs like ZeroDivisionError.
#   4. After three failures it returns None silently instead of raising.
#   5. Neither uses functools.wraps, so names and docstrings are lost.
#   Also: retry's wrapper doesn't accept keyword arguments.
# ---------------------------------------------------------------------------
def cached(func: Callable) -> Callable:
    store: dict = {}

    @functools.wraps(func)
    def wrapper(*args: object, **kwargs: object) -> object:
        key = (args, tuple(sorted(kwargs.items())))
        if key not in store:
            store[key] = func(*args, **kwargs)
        return store[key]
    return wrapper


def retry(times: int, on: type[Exception]) -> Callable:
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args: object, **kwargs: object) -> object:
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except on:
                    if attempt == times:
                        raise
        return wrapper
    return decorator


@cached
def price(item: str, currency: str = "INR") -> str:
    """Look up a price."""
    return f"{item}-{currency}"


@retry(3, on=ConnectionError)
def divide(a: float, b: float) -> float:
    return a / b


# ---------------------------------------------------------------------------
# Exercise 2: a store with optional layers
# ---------------------------------------------------------------------------
class Store(ABC):
    @abstractmethod
    def write(self, key: str, text: str) -> None: ...

    @abstractmethod
    def read(self, key: str) -> str: ...


class MemoryStore(Store):
    def __init__(self) -> None:
        self.data: dict[str, str] = {}

    def write(self, key: str, text: str) -> None:
        self.data[key] = text

    def read(self, key: str) -> str:
        return self.data[key]


class StoreDecorator(Store):
    def __init__(self, inner: Store) -> None:
        self._inner = inner

    def write(self, key: str, text: str) -> None:
        self._inner.write(key, text)

    def read(self, key: str) -> str:
        return self._inner.read(key)


class Compressed(StoreDecorator):
    """Collapses double spaces. This loses information, so read() can't undo it."""

    def write(self, key: str, text: str) -> None:
        super().write(key, text.replace("  ", " "))


class Encrypted(StoreDecorator):
    """Reverses the text: a stand-in for real encryption."""

    def write(self, key: str, text: str) -> None:
        super().write(key, text[::-1])

    def read(self, key: str) -> str:
        return super().read(key)[::-1]


class Logged(StoreDecorator):
    def __init__(self, inner: Store, log: list[str]) -> None:
        super().__init__(inner)
        self._log = log

    def write(self, key: str, text: str) -> None:
        self._log.append(f"write {key}")
        super().write(key, text)


# ---------------------------------------------------------------------------
# Exercise 3: coffee shop
# ---------------------------------------------------------------------------
class Beverage(ABC):
    @abstractmethod
    def cost(self) -> int: ...

    @abstractmethod
    def description(self) -> str: ...


class Espresso(Beverage):
    def cost(self) -> int:
        return 120

    def description(self) -> str:
        return "Espresso"


class Tea(Beverage):
    def cost(self) -> int:
        return 60

    def description(self) -> str:
        return "Tea"


class AddOn(Beverage):
    price = 0

    def __init__(self, inner: Beverage) -> None:
        self._inner = inner

    def cost(self) -> int:
        return self._inner.cost() + self.price

    def description(self) -> str:
        return f"{self._inner.description()} + {type(self).__name__}"


class Milk(AddOn):
    price = 20


class Caramel(AddOn):
    price = 35


class ExtraShot(AddOn):
    price = 50


class HappyHour(AddOn):
    def cost(self) -> int:
        return self._inner.cost() * 80 // 100

    def description(self) -> str:
        return f"({self._inner.description()}) at 20% off"


def main() -> None:
    print("Exercise 1: decorators that behave")
    assert price("pen") == "pen-INR" and price("pen", currency="USD") == "pen-USD"
    assert price.__name__ == "price" and divide(6, 3) == 2
    try:
        divide(1, 0)
    except ZeroDivisionError as error:
        print(f"  a real bug is reported: {error}")

    print("\nExercise 2: any combination of layers")
    memory, log = MemoryStore(), []
    store = Logged(Compressed(Encrypted(memory)), log)
    store.write("a", "hello  world")
    assert store.read("a") == "hello world" and memory.data["a"] == "dlrow olleh"
    print(f"  stored {memory.data['a']!r}, read {store.read('a')!r}, log {log}")

    print("\nExercise 3: coffee shop")
    for drink in (
        Milk(Milk(Espresso())),
        HappyHour(Caramel(Espresso())),
        Caramel(HappyHour(Espresso())),
        ExtraShot(Tea()),
    ):
        print(f"  {drink.description()}: {drink.cost()}")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. How does Decorator avoid a class explosion?
   Each feature is one wrapper class, and combinations are made by stacking
   objects. Three features on two base classes need five classes instead of
   one class per combination.

2. GoF pattern vs Python's @decorator?
   The GoF pattern wraps an object at runtime, so each object can have
   different layers. Python's syntax wraps a function once, where it's
   defined. The idea of adding behaviour around a call is the same.

3. Why functools.wraps?
   It copies the name, docstring and signature information to the wrapper.
   Without it, logs show "wrapper", help() is empty, and tools that inspect
   the signature, such as FastAPI, see the wrong one.

4. Decorator vs Proxy?
   Both keep the interface. A decorator adds behaviour, and the caller
   usually stacks it on purpose. A proxy controls access to the object, for
   example by creating it lazily or checking permissions.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

"""Decorator in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

import functools
from abc import ABC, abstractmethod
from collections.abc import Callable


# Demo 1 (Steps 2 and 3): stackable object decorators.
class Notifier(ABC):
    @abstractmethod
    def send(self, message: str) -> str: ...


class EmailNotifier(Notifier):
    def send(self, message: str) -> str:
        return f"email: {message}"


class NotifierDecorator(Notifier):
    def __init__(self, inner: Notifier) -> None:
        self._inner = inner

    def send(self, message: str) -> str:
        return self._inner.send(message)


class WithSignature(NotifierDecorator):
    def send(self, message: str) -> str:
        return super().send(message + " -- Team")


class Shouting(NotifierDecorator):
    def send(self, message: str) -> str:
        return super().send(message.upper())


# Demo 2 (Step 4 and Going deeper): function decorators.
def retry(times: int) -> Callable:
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args: object, **kwargs: object) -> object:
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except ConnectionError as error:
                    print(f"  attempt {attempt} failed: {error}")
                    if attempt == times:
                        raise
        return wrapper
    return decorator


failures = iter([True, True, False])


@retry(3)
def fetch() -> str:
    """Fetch something from an unreliable server."""
    if next(failures):
        raise ConnectionError("timeout")
    return "data"


def main() -> None:
    print("Demo 1: same layers, different order")
    print(f"  {Shouting(WithSignature(EmailNotifier())).send('hi')}")
    print(f"  {WithSignature(Shouting(EmailNotifier())).send('hi')}")

    print("\nDemo 2: a function decorator with an argument")
    print(f"  result: {fetch()}")
    print(f"  name and docstring kept: {fetch.__name__}, {fetch.__doc__!r}")


if __name__ == "__main__":
    main()

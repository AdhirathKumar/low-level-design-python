"""Observer in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

from collections.abc import Callable

PriceObserver = Callable[[str, int], None]


# Step 2: the subject knows only that observers can be called.
class Stock:
    def __init__(self, symbol: str, price: int) -> None:
        self.symbol = symbol
        self._price = price
        self._observers: list[PriceObserver] = []

    def subscribe(self, observer: PriceObserver) -> Callable[[], None]:
        self._observers.append(observer)
        return lambda: self._observers.remove(observer)  # call it to unsubscribe

    @property
    def price(self) -> int:
        return self._price

    @price.setter
    def price(self, value: int) -> None:
        if value == self._price:
            return
        self._price = value  # change first, then notify
        for observer in tuple(self._observers):
            try:
                observer(self.symbol, value)
            except Exception as error:  # one bad observer must not stop the rest
                print(f"  [observer failed] {error}")


def display(symbol: str, price: int) -> None:
    print(f"  [display] {symbol} is now {price}")


def broken(symbol: str, price: int) -> None:
    raise RuntimeError("no connection")


class PriceAlert:
    def __init__(self, limit: int) -> None:
        self._limit = limit

    def __call__(self, symbol: str, price: int) -> None:
        if price > self._limit:
            print(f"  [alert] {symbol} passed {self._limit}")


def main() -> None:
    stock = Stock("ACME", 100)
    stop_display = stock.subscribe(display)
    stock.subscribe(broken)
    stock.subscribe(PriceAlert(limit=120))

    print("Demo 1: everyone is told, even though one observer fails")
    stock.price = 130

    print("\nDemo 2: no change, no notification")
    stock.price = 130

    print("\nDemo 3: after unsubscribing")
    stop_display()
    stock.price = 140


if __name__ == "__main__":
    main()

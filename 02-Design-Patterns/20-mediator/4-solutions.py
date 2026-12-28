"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

from collections import deque
from collections.abc import Callable


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. cleared() pops from the end, so the plane that asked last lands first.
#   2. cleared() lets the next plane land without setting self.runway, so
#      another plane can be sent to the same runway.
#   3. emergency() changes other planes directly, bypassing the tower.
#   4. Planes hold references to each other, which is the coupling the tower
#      should remove.
#   Also: any plane can call cleared(), even one that isn't on the runway.
# ---------------------------------------------------------------------------
class Tower:
    def __init__(self) -> None:
        self._runway: Plane | None = None
        self._waiting: deque[Plane] = deque()

    @property
    def on_runway(self) -> str | None:
        return self._runway.name if self._runway else None

    def request(self, plane: "Plane", emergency: bool = False) -> None:
        if emergency:
            self._waiting.appendleft(plane)
        else:
            self._waiting.append(plane)
        self._next()

    def cleared(self, plane: "Plane") -> None:
        if plane is not self._runway:
            raise ValueError(f"{plane.name} is not on the runway")
        self._runway = None
        self._next()

    def _next(self) -> None:
        if self._runway is None and self._waiting:
            self._runway = self._waiting.popleft()
            self._runway.land()


class Plane:
    def __init__(self, name: str, tower: Tower) -> None:
        self.name = name
        self.landed = False
        self._tower = tower

    def request_landing(self, emergency: bool = False) -> None:
        self._tower.request(self, emergency)

    def leave_runway(self) -> None:
        self._tower.cleared(self)

    def land(self) -> None:
        self.landed = True


# ---------------------------------------------------------------------------
# Exercise 2: fields report changes, the form decides
# ---------------------------------------------------------------------------
class Field:
    def __init__(self, changed: Callable[[], None]) -> None:
        self.enabled = True
        self._changed = changed


class Checkbox(Field):
    checked = False

    def toggle(self) -> None:
        self.checked = not self.checked
        self._changed()


class AddressField(Field):
    text = ""

    def type(self, text: str) -> None:
        if self.enabled:
            self.text = text
            self._changed()


class SubmitButton:
    enabled = False


class CheckoutForm:
    def __init__(self) -> None:
        self.same_as_billing = Checkbox(self._update)
        self.address = AddressField(self._update)
        self.submit = SubmitButton()

    def _update(self) -> None:
        same = self.same_as_billing.checked
        self.address.enabled = not same
        self.submit.enabled = same or bool(self.address.text)


# ---------------------------------------------------------------------------
# Exercise 3: auction house
# ---------------------------------------------------------------------------
class InvalidBid(Exception):
    pass


class Bidder:
    def __init__(self, name: str, budget: int) -> None:
        self.name = name
        self.budget = budget
        self.messages: list[str] = []
        self.house: AuctionHouse | None = None

    def bid(self, amount: int) -> None:
        if self.house is None:
            raise InvalidBid("register first")
        self.house.place_bid(self, amount)

    def notify(self, message: str) -> None:
        self.messages.append(message)


class AuctionHouse:
    def __init__(self) -> None:
        self._bidders: list[Bidder] = []
        self._item: str | None = None
        self._minimum = 0
        self._best: tuple[int, Bidder] | None = None

    def register(self, bidder: Bidder) -> None:
        self._bidders.append(bidder)
        bidder.house = self

    def start(self, item: str, minimum: int) -> None:
        if self._item is not None:
            raise RuntimeError("an auction is already running")
        self._item, self._minimum, self._best = item, minimum, None

    def place_bid(self, bidder: Bidder, amount: int) -> None:
        if self._item is None:
            raise InvalidBid("no auction is running")
        if amount > bidder.budget:
            raise InvalidBid("over budget")
        if self._best is None and amount < self._minimum:
            raise InvalidBid(f"minimum is {self._minimum}")
        if self._best is not None and amount <= self._best[0]:
            raise InvalidBid(f"highest bid is {self._best[0]}")
        self._best = (amount, bidder)
        for other in self._bidders:
            if other is not bidder:
                other.notify(f"{self._item} is now at {amount}")

    def close(self) -> tuple[str, int] | None:
        self._item, best = None, self._best
        if best is None:
            return None
        amount, winner = best
        winner.budget -= amount
        return winner.name, amount


def main() -> None:
    print("Exercise 1: in order, one at a time")
    tower = Tower()
    planes = [Plane(name, tower) for name in ("A1", "B2", "C3", "SOS")]
    for plane in planes[:3]:
        plane.request_landing()
    planes[3].request_landing(emergency=True)
    order = [tower.on_runway]
    for _ in range(3):
        next(p for p in planes if p.name == tower.on_runway).leave_runway()
        order.append(tower.on_runway)
    assert order == ["A1", "SOS", "B2", "C3"]
    print(f"  {order}")

    print("\nExercise 2: the form holds the rules")
    form = CheckoutForm()
    form.same_as_billing.toggle()
    form.address.type("ignored")
    assert form.submit.enabled and form.address.text == ""
    form.same_as_billing.toggle()
    assert not form.submit.enabled
    form.address.type("Pune")
    print(f"  submit enabled: {form.submit.enabled}")

    print("\nExercise 3: auction")
    house, asha, ravi = AuctionHouse(), Bidder("asha", 500), Bidder("ravi", 300)
    house.register(asha)
    house.register(ravi)
    house.start("lamp", minimum=100)
    ravi.bid(100)
    asha.bid(250)
    for bidder, amount in ((ravi, 250), (ravi, 400)):
        try:
            bidder.bid(amount)
        except InvalidBid as error:
            print(f"  {bidder.name} bids {amount}: refused ({error})")
    assert house.close() == ("asha", 250) and asha.budget == 250
    print(f"  ravi heard {ravi.messages}")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. What problem does Mediator solve?
   Many objects that all refer to each other are hard to change and reuse.
   With a mediator each knows only the centre, and the rules for how they
   interact are in one class.

2. Mediator vs Observer?
   An observer subject announces a change and doesn't care what happens. A
   mediator decides what happens: who is told, in what order, and what's
   allowed.

3. Mediator vs Facade?
   A facade is one-way: outsiders call it, and the subsystems don't know it
   exists. With a mediator, the participants know it and talk through it in
   both directions.

4. What's the main risk?
   The mediator becomes a god class. I keep it to coordination, leave each
   participant's own logic where it is, and split it by topic when it grows.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

from enum import Enum


class InvalidAction(Exception):
    pass


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. `self.state == "stopped" or "paused"` is always true, because a
#      non-empty string is truthy. Even a locked player starts playing.
#   2. pause() has no check, so a stopped or locked player becomes paused.
#   3. stop() ignores a paused player.
#   4. lock() forgets the previous state, so unlocking a playing player always
#      gives "stopped", with the old position.
#   With one table, every rule is visible, and a lock is a separate flag.
# ---------------------------------------------------------------------------
class PlayerState(Enum):
    STOPPED = "stopped"
    PLAYING = "playing"
    PAUSED = "paused"


class Player:
    _TRANSITIONS = {
        (PlayerState.STOPPED, "play"): PlayerState.PLAYING,
        (PlayerState.PAUSED, "play"): PlayerState.PLAYING,
        (PlayerState.PLAYING, "pause"): PlayerState.PAUSED,
        (PlayerState.PLAYING, "stop"): PlayerState.STOPPED,
        (PlayerState.PAUSED, "stop"): PlayerState.STOPPED,
    }

    def __init__(self) -> None:
        self.state = PlayerState.STOPPED
        self.position = 0
        self.locked = False

    def _apply(self, action: str) -> bool:
        """Change state if the table allows it. Returns whether it did."""
        target = self._TRANSITIONS.get((self.state, action))
        if self.locked or target is None:
            return False
        self.state = target
        return True

    def play(self) -> None:
        self._apply("play")

    def pause(self) -> None:
        self._apply("pause")

    def stop(self) -> None:
        if self._apply("stop"):
            self.position = 0

    def lock(self) -> None:
        self.locked = True

    def unlock(self) -> None:
        self.locked = False


# ---------------------------------------------------------------------------
# Exercise 2: support ticket
# ---------------------------------------------------------------------------
class Status(Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"


class Action(Enum):
    START = "start"
    STOP = "stop"
    RESOLVE = "resolve"
    REOPEN = "reopen"
    CLOSE = "close"


RULES: dict[Status, dict[Action, Status]] = {
    Status.OPEN: {Action.START: Status.IN_PROGRESS, Action.CLOSE: Status.CLOSED},
    Status.IN_PROGRESS: {Action.RESOLVE: Status.RESOLVED, Action.STOP: Status.OPEN},
    Status.RESOLVED: {Action.CLOSE: Status.CLOSED, Action.REOPEN: Status.OPEN},
    Status.CLOSED: {},
}


class Ticket:
    def __init__(self) -> None:
        self._status = Status.OPEN
        self._history: list[tuple[Status, Action, Status]] = []

    @property
    def status(self) -> Status:
        return self._status

    @property
    def history(self) -> tuple[tuple[Status, Action, Status], ...]:
        return tuple(self._history)

    def allowed_actions(self) -> list[Action]:
        return list(RULES[self._status])

    def update(self, action: Action) -> None:
        target = RULES[self._status].get(action)
        if target is None:
            allowed = [a.value for a in self.allowed_actions()] or "nothing"
            raise InvalidAction(f"can't {action.value} when {self._status.value}; allowed: {allowed}")
        self._history.append((self._status, action, target))
        self._status = target


# ---------------------------------------------------------------------------
# Exercise 3: vending machine
# ---------------------------------------------------------------------------
class MachineState:
    def insert(self, machine: "VendingMachine", amount: int) -> None:
        if amount <= 0:
            raise ValueError("amount must be positive")
        machine.money += amount
        machine.state = HasCoin()

    def select(self, machine: "VendingMachine") -> int:
        raise InvalidAction("insert money first")

    def cancel(self, machine: "VendingMachine") -> int:
        return 0


class NoCoin(MachineState):
    pass


class HasCoin(MachineState):
    def select(self, machine: "VendingMachine") -> int:
        if machine.money < machine.price:
            raise InvalidAction(f"{machine.price - machine.money} more needed")
        change, machine.money = machine.money - machine.price, 0
        machine.stock -= 1
        machine.state = NoCoin() if machine.stock else SoldOut()
        return change

    def cancel(self, machine: "VendingMachine") -> int:
        refund, machine.money = machine.money, 0
        machine.state = NoCoin()
        return refund


class SoldOut(MachineState):
    def insert(self, machine: "VendingMachine", amount: int) -> None:
        raise InvalidAction("sold out")

    def select(self, machine: "VendingMachine") -> int:
        raise InvalidAction("sold out")


class VendingMachine:
    def __init__(self, stock: int, price: int) -> None:
        self.stock = stock
        self.price = price
        self.money = 0
        self.state: MachineState = NoCoin() if stock else SoldOut()

    def insert(self, amount: int) -> None:
        self.state.insert(self, amount)

    def select(self) -> int:
        return self.state.select(self)

    def cancel(self) -> int:
        return self.state.cancel(self)

    def refill(self, count: int) -> None:
        if count <= 0:
            raise ValueError("count must be positive")
        self.stock += count
        if isinstance(self.state, SoldOut):
            self.state = NoCoin()


def main() -> None:
    print("Exercise 1: media player")
    player = Player()
    player.pause()
    assert player.state is PlayerState.STOPPED
    player.play()
    player.position = 42
    player.lock()
    player.stop()
    player.unlock()
    assert player.state is PlayerState.PLAYING and player.position == 42
    player.pause()
    player.stop()
    print(f"  {player.state.value} at {player.position}")

    print("\nExercise 2: ticket")
    ticket = Ticket()
    ticket.update(Action.START)
    try:
        ticket.update(Action.CLOSE)
    except InvalidAction as error:
        print(f"  {error}")
    ticket.update(Action.RESOLVE)
    assert len(ticket.history) == 2

    print("\nExercise 3: vending machine")
    machine = VendingMachine(stock=1, price=20)
    machine.insert(10)
    for attempt in ("too little money", "enough", "sold out"):
        try:
            if attempt == "enough":
                machine.insert(15)
            print(f"  {attempt}: change {machine.select()}")
        except InvalidAction as error:
            print(f"  {attempt}: {error}")
    machine.refill(2)
    machine.insert(5)
    assert machine.cancel() == 5 and machine.stock == 2


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. What problem does State solve?
   Behaviour that depends on a status, with the same if-checks repeated in
   every method. Each state becomes a class that knows what it allows, so
   missing cases are refused by default.

2. When is a transition table better?
   When states differ only in what's allowed next. A table shows all the
   rules at once and is easy to test. I move to classes when an action does
   different work in different states.

3. State vs Strategy?
   A state object moves the context to another state as things happen. A
   strategy is chosen from outside and doesn't replace itself.

4. Raise or ignore?
   Raise by default, so mistakes are seen; an API can turn that into a 409.
   Ignoring makes sense for hardware-like controls, such as pressing play
   twice. I'd ask the interviewer.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

from abc import ABC, abstractmethod


class Command(ABC):
    @abstractmethod
    def execute(self) -> None: ...

    @abstractmethod
    def undo(self) -> None: ...


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. Move.undo() resets x to 0 instead of moving back by dx.
#   2. Paint remembers the old colour when it's created, not when it runs. If
#      another Paint runs in between, undo restores the wrong colour.
#   3. Canvas.run() doesn't clear the undone stack, so redo can replay a
#      command from an abandoned history.
#   Also: undo() and redo() crash when there's nothing to do.
# ---------------------------------------------------------------------------
class Shape:
    def __init__(self) -> None:
        self.x = 0
        self.colour = "black"


class Move(Command):
    def __init__(self, shape: Shape, dx: int) -> None:
        self._shape = shape
        self._dx = dx

    def execute(self) -> None:
        self._shape.x += self._dx

    def undo(self) -> None:
        self._shape.x -= self._dx


class Paint(Command):
    def __init__(self, shape: Shape, colour: str) -> None:
        self._shape = shape
        self._colour = colour
        self._old = ""

    def execute(self) -> None:
        self._old = self._shape.colour
        self._shape.colour = self._colour

    def undo(self) -> None:
        self._shape.colour = self._old


class Canvas:
    def __init__(self) -> None:
        self._done: list[Command] = []
        self._undone: list[Command] = []

    def run(self, command: Command) -> None:
        command.execute()
        self._done.append(command)
        self._undone.clear()

    def undo(self) -> None:
        if self._done:
            command = self._done.pop()
            command.undo()
            self._undone.append(command)

    def redo(self) -> None:
        if self._undone:
            command = self._undone.pop()
            command.execute()
            self._done.append(command)


# ---------------------------------------------------------------------------
# Exercise 2: programmable remote
# ---------------------------------------------------------------------------
class Light:
    def __init__(self) -> None:
        self.on = False


class Fan:
    MAX_SPEED = 3

    def __init__(self, speed: int = 0) -> None:
        self.speed = speed


class SetLight(Command):
    def __init__(self, light: Light, on: bool) -> None:
        self._light = light
        self._on = on
        self._before = False

    def execute(self) -> None:
        self._before = self._light.on
        self._light.on = self._on

    def undo(self) -> None:
        self._light.on = self._before


class FanFaster(Command):
    def __init__(self, fan: Fan) -> None:
        self._fan = fan
        self._before: list[int] = []  # one command object is pressed many times

    def execute(self) -> None:
        self._before.append(self._fan.speed)
        self._fan.speed = min(self._fan.speed + 1, Fan.MAX_SPEED)

    def undo(self) -> None:
        self._fan.speed = self._before.pop()


class Remote:
    def __init__(self) -> None:
        self._buttons: dict[int, Command] = {}
        self._last: Command | None = None

    def assign(self, button: int, command: Command) -> None:
        self._buttons[button] = command

    def press(self, button: int) -> None:
        command = self._buttons.get(button)
        if command is not None:
            command.execute()
            self._last = command

    def undo(self) -> None:
        if self._last is not None:
            self._last.undo()
            self._last = None


# ---------------------------------------------------------------------------
# Exercise 3: transactions
# ---------------------------------------------------------------------------
class InsufficientFunds(Exception):
    pass


class Account:
    def __init__(self, name: str, balance: int) -> None:
        self.name = name
        self._balance = balance

    @property
    def balance(self) -> int:
        return self._balance

    def deposit(self, amount: int) -> None:
        self._balance += amount

    def withdraw(self, amount: int) -> None:
        if amount > self._balance:
            raise InsufficientFunds(self.name)
        self._balance -= amount


class Deposit(Command):
    def __init__(self, account: Account, amount: int) -> None:
        self._account = account
        self._amount = amount

    def execute(self) -> None:
        self._account.deposit(self._amount)

    def undo(self) -> None:
        self._account.withdraw(self._amount)


class Withdraw(Command):
    def __init__(self, account: Account, amount: int) -> None:
        self._account = account
        self._amount = amount

    def execute(self) -> None:
        self._account.withdraw(self._amount)

    def undo(self) -> None:
        self._account.deposit(self._amount)


class Transaction(Command):
    def __init__(self, commands: list[Command]) -> None:
        self._commands = list(commands)

    def execute(self) -> None:
        completed: list[Command] = []
        try:
            for command in self._commands:
                command.execute()
                completed.append(command)
        except Exception:
            for command in reversed(completed):
                command.undo()
            raise

    def undo(self) -> None:
        for command in reversed(self._commands):
            command.undo()


def transfer(source: Account, target: Account, amount: int) -> Transaction:
    return Transaction([Withdraw(source, amount), Deposit(target, amount)])


def main() -> None:
    print("Exercise 1: honest undo")
    shape, canvas = Shape(), Canvas()
    canvas.run(Move(shape, 5))
    canvas.run(Move(shape, 3))
    canvas.undo()
    assert shape.x == 5
    red, blue = Paint(shape, "red"), Paint(shape, "blue")
    canvas.run(red)
    canvas.run(blue)
    canvas.undo()
    assert shape.colour == "red"
    canvas.run(Move(shape, 1))
    canvas.redo()
    assert (shape.x, shape.colour) == (6, "red")
    print(f"  x={shape.x}, colour={shape.colour}")

    print("\nExercise 2: programmable remote")
    light, fan, remote = Light(), Fan(speed=3), Remote()
    remote.assign(1, SetLight(light, True))
    remote.assign(3, FanFaster(fan))
    remote.press(1)
    remote.press(9)
    remote.press(3)
    remote.undo()
    assert light.on and fan.speed == 3
    print(f"  light={light.on}, fan={fan.speed}")

    print("\nExercise 3: rollback")
    a, b, c = Account("a", 100), Account("b", 0), Account("c", 10)
    transfer(a, b, 60).execute()
    failing = Transaction([Deposit(b, 5), Withdraw(a, 40), Withdraw(c, 999)])
    try:
        failing.execute()
    except InsufficientFunds as error:
        print(f"  not enough in {error}; balances {a.balance}, {b.balance}, {c.balance}")
    assert (a.balance, b.balance, c.balance) == (40, 60, 10)


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. Why turn an action into an object?
   Because objects can be stored. That gives undo history, queues, logs,
   retries and macros. The code that triggers an action also no longer needs
   to know how it's done.

2. How do you implement undo and redo?
   Two stacks of commands. Running pushes to "done" and clears "undone". Undo
   pops from "done", reverses the command and pushes it to "undone". Redo does
   the opposite.

3. Command or Memento?
   Command when each action is easy to reverse, because it stores very
   little. Memento when reversing is hard or error-prone, because restoring a
   snapshot always works but costs memory.

4. When is it too much?
   When the action runs immediately and nobody needs undo, queueing or
   logging. Then a function call, or functools.partial, does the job.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

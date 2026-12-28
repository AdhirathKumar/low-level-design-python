"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

from abc import ABC, abstractmethod


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. body() isn't abstract, so the typo bdy() in StockReport goes unnoticed
#      and the report is empty.
#   2. close() isn't in a finally block, so an error in body() skips it.
#   3. SalesReport overrides open() without super(), so "open" is lost. Give
#      subclasses a separate, empty hook instead.
# ---------------------------------------------------------------------------
class Report(ABC):
    def __init__(self) -> None:
        self.log: list[str] = []

    def generate(self) -> list[str]:
        self.log.append("open")
        try:
            self.header()
            self.body()
        finally:
            self.log.append("close")
        return self.log

    def header(self) -> None:
        """Hook."""

    @abstractmethod
    def body(self) -> None: ...


class SalesReport(Report):
    def __init__(self, total: int, days: int) -> None:
        super().__init__()
        self._total = total
        self._days = days

    def header(self) -> None:
        self.log.append("header")

    def body(self) -> None:
        self.log.append(f"average {self._total / self._days}")


# ---------------------------------------------------------------------------
# Exercise 2: two-player games
# ---------------------------------------------------------------------------
class Game(ABC):
    def play(self, moves: list[int]) -> list[str]:
        log, turn = [], 0
        for move in moves:
            log.append(f"p{turn + 1}{self.make_move(turn, move)}")
            turn = 1 - turn
            if self.is_over():
                log.append(f"p{self.winner(last_player=1 - turn) + 1} wins")
                return log
        raise ValueError("ran out of moves before the game ended")

    @abstractmethod
    def make_move(self, player: int, move: int) -> str: ...

    @abstractmethod
    def is_over(self) -> bool: ...

    @abstractmethod
    def winner(self, last_player: int) -> int: ...


class Dice(Game):
    def __init__(self) -> None:
        self._scores = [0, 0]

    def make_move(self, player: int, move: int) -> str:
        self._scores[player] += move
        return f"={self._scores[player]}"

    def is_over(self) -> bool:
        return max(self._scores) >= 10

    def winner(self, last_player: int) -> int:
        return self._scores.index(max(self._scores))


class Takeaway(Game):
    def __init__(self) -> None:
        self._left = 7

    def make_move(self, player: int, move: int) -> str:
        self._left -= move
        return f" leaves {self._left}"

    def is_over(self) -> bool:
        return self._left <= 0

    def winner(self, last_player: int) -> int:
        return last_player


# ---------------------------------------------------------------------------
# Exercise 3: data pipeline
# ---------------------------------------------------------------------------
class Pipeline(ABC):
    def __init__(self) -> None:
        self.steps: list[str] = []

    def run(self) -> None:
        self.connect()
        try:
            rows = self.extract()
            rows = self.transform(rows)
            self.load(rows)
        except Exception as error:
            self.on_error(error)
            raise
        finally:
            self.disconnect()

    def connect(self) -> None:
        self.steps.append("connect")

    def disconnect(self) -> None:
        self.steps.append("disconnect")

    @abstractmethod
    def extract(self) -> list[str]: ...

    @abstractmethod
    def load(self, rows: list[str]) -> None: ...

    def transform(self, rows: list[str]) -> list[str]:
        return rows

    def on_error(self, error: Exception) -> None:
        """Hook."""


class UppercaseNames(Pipeline):
    def extract(self) -> list[str]:
        self.steps.append("extract")
        return ["asha", "ravi"]

    def transform(self, rows: list[str]) -> list[str]:
        self.steps.append("transform")
        return [row.upper() for row in rows]

    def load(self, rows: list[str]) -> None:
        self.steps.append(f"load {rows}")


class FailingLoad(UppercaseNames):
    def load(self, rows: list[str]) -> None:
        raise ConnectionError("database is down")

    def on_error(self, error: Exception) -> None:
        self.steps.append(f"error: {error}")


def main() -> None:
    print("Exercise 1: always closed")
    print(f"  {SalesReport(100, 4).generate()}")
    broken = SalesReport(100, 0)
    try:
        broken.generate()
    except ZeroDivisionError:
        print(f"  after an error: {broken.log}")
    assert broken.log[-1] == "close"

    print("\nExercise 2: one loop, two games")
    assert Dice().play([6, 5, 5]) == ["p1=6", "p2=5", "p1=11", "p1 wins"]
    assert Takeaway().play([3, 3, 1]) == ["p1 leaves 4", "p2 leaves 1", "p1 leaves 0", "p1 wins"]
    print(f"  {Takeaway().play([3, 3, 1])}")

    print("\nExercise 3: pipeline")
    good, bad = UppercaseNames(), FailingLoad()
    good.run()
    print(f"  {good.steps}")
    try:
        bad.run()
    except ConnectionError:
        print(f"  {bad.steps}")
    assert bad.steps[-1] == "disconnect"


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. What stays fixed and what varies?
   The order of the steps is fixed in one parent method. Individual steps
   vary, and subclasses provide them.

2. Hook vs abstract step?
   An abstract step must be written, or the class can't be created. A hook
   has a default, usually doing nothing, and overriding it is optional.

3. Template Method or Strategy?
   Template Method when the workflow is stable and only small steps differ
   per type. Strategy when a whole algorithm changes, when I need to swap it
   at runtime, or when variations must be combined.

4. Why is an empty hook better than calling super()?
   People forget super(), and nothing warns them. With a separate hook the
   parent's own work always runs, whatever the subclass does.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

from abc import ABC, abstractmethod
from enum import IntEnum


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. Stops are served in the order requested: 5, 1, 4 travels 12 floors.
#   2. Duplicate requests are stored twice, so the doors open twice.
#   3. step() crashes with an IndexError when there are no stops.
#   4. The controller compares e.floor - floor without abs(), so an elevator
#      far below always beats one that's close above.
#   5. Direction is ignored when choosing an elevator.
# ---------------------------------------------------------------------------
class Direction(IntEnum):
    UP = 1
    IDLE = 0
    DOWN = -1


class Elevator:
    def __init__(self, floor: int = 0) -> None:
        self.floor = floor
        self.direction = Direction.IDLE
        self._stops: set[int] = set()

    def request(self, floor: int) -> None:
        self._stops.add(floor)

    def step(self) -> str | None:
        if self.floor in self._stops:
            self._stops.remove(self.floor)
            return f"open {self.floor}"
        self.direction = self._choose_direction()
        self.floor += self.direction
        return None

    def _choose_direction(self) -> Direction:
        if not self._stops:
            return Direction.IDLE
        ahead = any((stop - self.floor) * self.direction > 0 for stop in self._stops)
        if ahead:
            return self.direction
        return Direction.UP if max(self._stops) > self.floor else Direction.DOWN

    def cost(self, floor: int) -> int:
        moving_away = (floor - self.floor) * self.direction < 0
        if not moving_away or not self._stops:
            return abs(floor - self.floor)
        turn = max(self._stops) if self.direction is Direction.UP else min(self._stops)
        return abs(turn - self.floor) + abs(turn - floor)


class Controller:
    def __init__(self, elevators: list[Elevator]) -> None:
        self._elevators = elevators

    def call(self, floor: int) -> Elevator:
        best = min(self._elevators, key=lambda e: e.cost(floor))
        best.request(floor)
        return best


# ---------------------------------------------------------------------------
# Exercise 2: scheduling strategies
# ---------------------------------------------------------------------------
class Schedule(ABC):
    @abstractmethod
    def next_stop(self, floor: int, direction: int, stops: list[int]) -> int: ...


class Fifo(Schedule):
    def next_stop(self, floor: int, direction: int, stops: list[int]) -> int:
        return stops[0]


class NearestFirst(Schedule):
    def next_stop(self, floor: int, direction: int, stops: list[int]) -> int:
        return min(stops, key=lambda s: abs(s - floor))


class Scan(Schedule):
    def next_stop(self, floor: int, direction: int, stops: list[int]) -> int:
        ahead = [s for s in stops if (s - floor) * direction > 0]
        return min(ahead or stops, key=lambda s: abs(s - floor))


def simulate(strategy: Schedule, start: int, stops: list[int]) -> tuple[list[int], int]:
    floor, direction, order, travelled = start, 1, [], 0
    remaining = list(stops)
    while remaining:  # so strategies are never asked about an empty list
        target = strategy.next_stop(floor, direction, remaining)
        remaining.remove(target)
        order.append(target)
        travelled += abs(target - floor)
        if target != floor:
            direction = 1 if target > floor else -1
        floor = target
    return order, travelled


# ---------------------------------------------------------------------------
# Exercise 3: hall calls with a direction
# ---------------------------------------------------------------------------
class DirectionalElevator:
    def __init__(self, floor: int = 0) -> None:
        self.floor = floor
        self.direction = Direction.IDLE
        self._car: set[int] = set()
        self._hall: dict[Direction, set[int]] = {Direction.UP: set(), Direction.DOWN: set()}

    def car_call(self, floor: int) -> None:
        self._car.add(floor)

    def hall_call(self, floor: int, direction: Direction) -> None:
        self._hall[direction].add(floor)

    def _all(self) -> set[int]:
        return self._car | self._hall[Direction.UP] | self._hall[Direction.DOWN]

    def _work_ahead(self) -> bool:
        return any((stop - self.floor) * self.direction > 0 for stop in self._all())

    def step(self) -> int | None:
        calls = self._all()
        if not calls:
            self.direction = Direction.IDLE
            return None
        if self.direction is Direction.IDLE:
            nearest = min(calls, key=lambda s: abs(s - self.floor))
            self.direction = Direction.DOWN if nearest < self.floor else Direction.UP
        # Nothing further this way: turn here. Calls for the other direction on
        # this floor can now be served.
        if not self._work_ahead() and self.floor not in self._car | self._hall[self.direction]:
            self.direction = Direction(-self.direction)
        if self.floor in self._car | self._hall[self.direction]:
            self._car.discard(self.floor)
            self._hall[self.direction].discard(self.floor)
            return self.floor
        self.floor += self.direction
        return None

    def run(self) -> list[int]:
        opened = []
        while self._all():
            if (floor := self.step()) is not None:
                opened.append(floor)
        return opened


def main() -> None:
    print("Exercise 1: on the way, once, and without crashing")
    elevator, events, steps = Elevator(), [], 0
    for floor in (5, 1, 4, 5):
        elevator.request(floor)
    while len(events) < 3:
        steps += 1
        if (event := elevator.step()) is not None:
            events.append(event)
    assert events == ["open 1", "open 4", "open 5"] and elevator.step() is None
    low, high = Elevator(0), Elevator(9)
    assert Controller([low, high]).call(8) is high
    print(f"  {events} in {steps} steps")

    print("\nExercise 2: three schedules, start 5, stops 9, 1, 6, 4")
    for strategy in (Fifo(), NearestFirst(), Scan()):
        order, travelled = simulate(strategy, 5, [9, 1, 6, 4])
        print(f"  {type(strategy).__name__:<13} {order} travels {travelled} floors")
    assert simulate(Scan(), 5, []) == ([], 0)

    print("\nExercise 3: calls with a direction")
    lift = DirectionalElevator()
    lift.car_call(6)
    lift.hall_call(3, Direction.DOWN)
    lift.hall_call(4, Direction.UP)
    opened = lift.run()
    assert opened == [4, 6, 3]
    lift.hall_call(9, Direction.DOWN)
    assert lift.run() == [9] and lift.step() is None and lift.direction is Direction.IDLE
    print(f"  doors open at {opened}")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. Where next?
   It keeps going in its current direction while there are stops ahead, then
   turns around. This is the SCAN algorithm. It avoids zigzagging and serves
   every stop within one full trip up and down.

2. Which elevator answers?
   A dispatch strategy compares how far each would travel before reaching the
   floor, including finishing its current direction. The lowest cost wins.
   It's a separate class because the rule often changes.

3. What is starvation?
   A request that waits forever because others are always preferred. "Nearest
   first" can do this to a far floor. SCAN can't, since every direction change
   brings the elevator past all remaining stops.

4. Only even floors?
   The elevator gets a set of floors it serves. The dispatcher considers only
   elevators that serve the requested floor, and car calls to other floors are
   refused.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

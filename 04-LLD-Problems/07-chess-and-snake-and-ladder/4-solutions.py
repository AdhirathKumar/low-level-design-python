"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

import random
from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass, field


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. A rook jumps over pieces: nothing checks the squares in between.
#   2. abs(dr) + abs(dc) == 3 also accepts (3, 0). A knight moves (1, 2).
#   3. Pawns always move "up", so black pawns go backwards. They can also
#      capture straight ahead, but never diagonally.
#   4. A piece can capture its own colour, and a rook can "move" to its own
#      square, after which `del` removes it from the board.
#   5. piece.position isn't updated, so the second move is judged from the
#      old square. Two places store the position: keep only one.
#   Also: nothing checks the edge of the board or whose turn it is.
#   The example file shows a correct version. Here is the rook alone.
# ---------------------------------------------------------------------------
Square = tuple[int, int]


def rook_can_move(pieces: dict[Square, str], start: Square, end: Square) -> bool:
    """pieces maps squares to colours."""
    same_row, same_column = start[0] == end[0], start[1] == end[1]
    if same_row == same_column or pieces.get(end) == pieces[start]:
        return False  # not a straight line, no move at all, or our own piece
    distance = abs(end[0] - start[0]) + abs(end[1] - start[1])
    step = ((end[0] - start[0]) // distance, (end[1] - start[1]) // distance)
    between = ((start[0] + step[0] * n, start[1] + step[1] * n) for n in range(1, distance))
    return not any(square in pieces for square in between)


# ---------------------------------------------------------------------------
# Exercise 2: movement as data
# ---------------------------------------------------------------------------
STRAIGHT = frozenset({(0, 1), (0, -1), (1, 0), (-1, 0)})
DIAGONAL = frozenset({(1, 1), (1, -1), (-1, 1), (-1, -1)})
JUMPS = frozenset((a, b) for a in (-2, -1, 1, 2) for b in (-2, -1, 1, 2) if abs(a) != abs(b))


@dataclass(frozen=True)
class Movement:
    slides: frozenset[Square] = frozenset()  # as far as possible
    steps: frozenset[Square] = frozenset()   # once

    def reachable(self, start: Square, occupied: frozenset[Square] = frozenset()) -> set[Square]:
        result: set[Square] = set()
        for directions, reach in ((self.slides, 7), (self.steps, 1)):
            for row_step, col_step in directions:
                for distance in range(1, reach + 1):
                    square = (start[0] + row_step * distance, start[1] + col_step * distance)
                    if not (0 <= square[0] < 8 and 0 <= square[1] < 8):
                        break
                    result.add(square)
                    if square in occupied:
                        break
        return result


MOVEMENTS = {
    "rook": Movement(slides=STRAIGHT),
    "bishop": Movement(slides=DIAGONAL),
    "queen": Movement(slides=STRAIGHT | DIAGONAL),
    "king": Movement(steps=STRAIGHT | DIAGONAL),
    "knight": Movement(steps=JUMPS),
    "archbishop": Movement(slides=DIAGONAL, steps=JUMPS),
}


def reachable_original(kind: str, row: int, col: int) -> set[Square]:
    """The rules of the original function, used to check the new version."""
    rules: dict[str, Callable[[int, int], bool]] = {
        "rook": lambda dr, dc: dr == 0 or dc == 0,
        "bishop": lambda dr, dc: dr == dc,
        "queen": lambda dr, dc: dr == dc or dr == 0 or dc == 0,
        "king": lambda dr, dc: max(dr, dc) == 1,
        "knight": lambda dr, dc: {dr, dc} == {1, 2},
    }
    squares = {(r, c) for r in range(8) for c in range(8)} - {(row, col)}
    return {(r, c) for r, c in squares if rules[kind](abs(r - row), abs(c - col))}


# ---------------------------------------------------------------------------
# Exercise 3: Snake & Ladder
# ---------------------------------------------------------------------------
class Die(ABC):
    @abstractmethod
    def roll(self) -> int: ...


class RandomDie(Die):
    def __init__(self, rng: random.Random) -> None:
        self._rng = rng

    def roll(self) -> int:
        return self._rng.randint(1, 6)


class LoadedDie(Die):
    """Gives fixed rolls, for tests."""

    def __init__(self, rolls: list[int]) -> None:
        self._rolls = iter(rolls)

    def roll(self) -> int:
        return next(self._rolls)


class Board:
    def __init__(self, size: int, jumps: dict[int, int]) -> None:
        for start, end in jumps.items():
            if not (1 <= start < size and 1 <= end <= size) or start == end:
                raise ValueError(f"invalid jump {start} -> {end}")
            if end in jumps:
                raise ValueError(f"the jump {start} -> {end} ends where another one starts")
        self.size = size
        self._jumps = dict(jumps)

    def land(self, position: int, roll: int) -> int:
        target = position + roll
        if target > self.size:
            return position  # the exact number is needed
        return self._jumps.get(target, target)


@dataclass
class Player:
    name: str
    position: int = 0


@dataclass
class SnakeGame:
    board: Board
    players: list[Player]
    die: Die
    log: list[str] = field(default_factory=list)

    MAX_SIXES = 3

    def __post_init__(self) -> None:
        if len(self.players) < 2:
            raise ValueError("at least 2 players are needed")

    def play(self) -> Player:
        while True:
            for player in self.players:
                self._take_turn(player)
                if player.position == self.board.size:
                    return player

    def _take_turn(self, player: Player) -> None:
        before, rolls = player.position, []
        while True:
            rolls.append(self.die.roll())
            if rolls == [6] * self.MAX_SIXES:
                player.position = before
                break
            player.position = self.board.land(player.position, rolls[-1])
            if rolls[-1] != 6 or player.position == self.board.size:
                break
        self.log.append(f"{player.name} {rolls}: {before} -> {player.position}")


def main() -> None:
    print("Exercise 1: a rook that can't jump")
    pieces = {(0, 0): "white", (0, 3): "black", (4, 0): "white"}
    assert rook_can_move(pieces, (0, 0), (0, 3)) and not rook_can_move(pieces, (0, 0), (0, 4))
    assert not rook_can_move(pieces, (0, 0), (4, 0)) and not rook_can_move(pieces, (0, 0), (0, 0))
    print("  blocked, own piece and 'no move' are refused")

    print("\nExercise 2: movement as data")
    for kind in ("rook", "bishop", "queen", "king", "knight"):
        for row in range(8):
            for col in range(8):
                assert MOVEMENTS[kind].reachable((row, col)) == reachable_original(kind, row, col)
    blocked = MOVEMENTS["rook"].reachable((0, 0), occupied=frozenset({(0, 2), (1, 0)}))
    assert blocked == {(0, 1), (0, 2), (1, 0)}
    print(f"  same as before; an archbishop on d4 reaches {len(MOVEMENTS['archbishop'].reachable((3, 3)))} squares")

    print("\nExercise 3: Snake & Ladder")
    board = Board(20, {4: 14, 17: 2})
    game = SnakeGame(board, [Player("asha"), Player("ravi")], LoadedDie([4, 6, 6, 6, 3, 1, 5, 6, 1, 6, 2, 4, 5]))
    winner = game.play()
    print("  " + "\n  ".join(game.log))
    print(f"  {winner.name} wins")
    for jumps in ({20: 5}, {3: 9, 9: 15}, {4: 40}):
        try:
            Board(20, jumps)
        except ValueError as error:
            print(f"  refused: {error}")
    random_game = SnakeGame(Board(100, {16: 6, 4: 25, 95: 13}), [Player("a"), Player("b")], RandomDie(random.Random(1)))
    assert random_game.play().position == 100


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. Which class decides?
   The piece knows how it moves, and the game decides if the move is legal.
   Legality depends on more than the piece: whose turn it is, and whether the
   king would be attacked afterwards.

2. How do you detect checkmate?
   Generate every legal move of the player whose turn it is. A move is legal
   if, after trying it, their king isn't attacked. No legal moves and in
   check is checkmate; no legal moves and not in check is stalemate.

3. How would you add castling?
   I'd turn Move into a small hierarchy where each move applies and undoes
   itself. Castling moves two pieces. The game offers it only if neither
   piece has moved, the squares between are free, and the king doesn't pass
   an attacked square.

4. Do you need Snake and Ladder classes?
   No. Both move a player from one square to another, so a dictionary of
   jumps is enough. I'd add classes if they behaved differently, for example
   a snake that bites only once.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

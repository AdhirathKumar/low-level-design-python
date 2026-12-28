"""Chess / Snake & Ladder in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

from abc import ABC, abstractmethod
from collections.abc import Iterator
from dataclasses import dataclass
from enum import Enum

Square = tuple[int, int]  # (row, column); white starts on rows 0 and 1


class IllegalMove(Exception):
    pass


class Colour(Enum):
    WHITE = 1  # the value is the direction in which pawns move
    BLACK = -1

    @property
    def other(self) -> "Colour":
        return Colour(-self.value)


class Piece(ABC):
    symbol = "?"

    def __init__(self, colour: Colour) -> None:
        self.colour = colour

    @abstractmethod
    def targets(self, board: "Board", start: Square) -> Iterator[Square]:
        """Squares this piece could move to, ignoring the king's safety."""

    def __str__(self) -> str:
        return self.symbol if self.colour is Colour.WHITE else self.symbol.lower()


STRAIGHT = ((0, 1), (0, -1), (1, 0), (-1, 0))
DIAGONAL = ((1, 1), (1, -1), (-1, 1), (-1, -1))


class DirectionalPiece(Piece):
    directions: tuple[Square, ...] = ()
    reach = 7  # how many steps in one direction

    def targets(self, board: "Board", start: Square) -> Iterator[Square]:
        for row_step, col_step in self.directions:
            for distance in range(1, self.reach + 1):
                square = (start[0] + row_step * distance, start[1] + col_step * distance)
                if not board.contains(square):
                    break
                occupant = board.at(square)
                if occupant is None or occupant.colour is not self.colour:
                    yield square
                if occupant is not None:
                    break  # blocked


class Rook(DirectionalPiece):
    symbol, directions = "R", STRAIGHT


class Bishop(DirectionalPiece):
    symbol, directions = "B", DIAGONAL


class Queen(DirectionalPiece):
    symbol, directions = "Q", STRAIGHT + DIAGONAL


class King(DirectionalPiece):
    symbol, directions, reach = "K", STRAIGHT + DIAGONAL, 1


class Knight(DirectionalPiece):
    symbol, reach = "N", 1
    directions = ((1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1))


class Pawn(Piece):
    symbol = "P"

    def targets(self, board: "Board", start: Square) -> Iterator[Square]:
        row, col = start
        step = self.colour.value
        first_row = 1 if self.colour is Colour.WHITE else 6
        one, two = (row + step, col), (row + 2 * step, col)
        if board.contains(one) and board.at(one) is None:
            yield one
            if row == first_row and board.at(two) is None:
                yield two
        for side in (-1, 1):  # pawns capture diagonally
            square = (row + step, col + side)
            occupant = board.at(square)
            if occupant is not None and occupant.colour is not self.colour:
                yield square


@dataclass(frozen=True)
class Move:
    start: Square
    end: Square
    captured: Piece | None


class Board:
    def __init__(self) -> None:
        self._squares: dict[Square, Piece] = {}

    @classmethod
    def standard(cls) -> "Board":
        board = cls()
        back_row = (Rook, Knight, Bishop, Queen, King, Bishop, Knight, Rook)
        for col, kind in enumerate(back_row):
            board.place(kind(Colour.WHITE), (0, col))
            board.place(Pawn(Colour.WHITE), (1, col))
            board.place(Pawn(Colour.BLACK), (6, col))
            board.place(kind(Colour.BLACK), (7, col))
        return board

    def contains(self, square: Square) -> bool:
        return 0 <= square[0] < 8 and 0 <= square[1] < 8

    def at(self, square: Square) -> Piece | None:
        return self._squares.get(square)

    def place(self, piece: Piece, square: Square) -> None:
        self._squares[square] = piece

    def pieces(self, colour: Colour) -> list[tuple[Square, Piece]]:
        return [(square, piece) for square, piece in self._squares.items() if piece.colour is colour]

    def apply(self, start: Square, end: Square) -> Move:
        move = Move(start, end, self.at(end))
        self._squares[end] = self._squares.pop(start)
        return move

    def undo(self, move: Move) -> None:
        self._squares[move.start] = self._squares.pop(move.end)
        if move.captured is not None:
            self._squares[move.end] = move.captured


class Game:
    def __init__(self, board: Board | None = None) -> None:
        self.board = board or Board.standard()
        self.turn = Colour.WHITE
        self._history: list[Move] = []

    def in_check(self, colour: Colour) -> bool:
        king = next(square for square, piece in self.board.pieces(colour) if isinstance(piece, King))
        return any(king in piece.targets(self.board, square) for square, piece in self.board.pieces(colour.other))

    def legal_targets(self, start: Square) -> list[Square]:
        piece = self.board.at(start)
        if piece is None or piece.colour is not self.turn:
            return []
        legal = []
        for end in list(piece.targets(self.board, start)):
            move = self.board.apply(start, end)  # try it...
            if not self.in_check(piece.colour):
                legal.append(end)
            self.board.undo(move)                # ...and take it back
        return legal

    def move(self, start: str, end: str) -> str:
        start_square, end_square = parse(start), parse(end)
        if end_square not in self.legal_targets(start_square):
            raise IllegalMove(f"{start} to {end}")
        self._history.append(self.board.apply(start_square, end_square))
        self.turn = self.turn.other
        return self.status()

    def undo(self) -> None:
        if self._history:
            self.board.undo(self._history.pop())
            self.turn = self.turn.other

    def status(self) -> str:
        can_move = any(self.legal_targets(square) for square, _ in self.board.pieces(self.turn))
        checked = self.in_check(self.turn)
        if not can_move:
            return "checkmate" if checked else "stalemate"
        return "check" if checked else "playing"


def parse(name: str) -> Square:
    """'e2' -> (1, 4)"""
    return int(name[1]) - 1, "abcdefgh".index(name[0])


def main() -> None:
    print("Demo 1: the shortest possible checkmate")
    game = Game()
    for start, end in (("f2", "f3"), ("e7", "e5"), ("g2", "g4"), ("d8", "h4")):
        print(f"  {start} -> {end}: {game.move(start, end)}")

    print("\nDemo 2: undo the mate and block the queen's path instead")
    game.undo()
    game.undo()
    print(f"  g2 -> g3: {game.move('g2', 'g3')}")
    print(f"  d8 -> h4: {game.move('d8', 'h4')}  <- the pawn on g3 is in the way")
    try:
        game.move("e1", "e3")
    except IllegalMove as error:
        print(f"  {error}: illegal, a king moves one step")

    print("\nDemo 3: a pinned piece can't expose its king")
    board = Board()
    for piece, square in (
        (King(Colour.WHITE), "e1"), (Bishop(Colour.WHITE), "e2"),
        (Rook(Colour.BLACK), "e8"), (King(Colour.BLACK), "a8"),
    ):
        board.place(piece, parse(square))
    pinned = Game(board)
    print(f"  the bishop on e2 has {len(pinned.legal_targets(parse('e2')))} legal moves")


if __name__ == "__main__":
    main()

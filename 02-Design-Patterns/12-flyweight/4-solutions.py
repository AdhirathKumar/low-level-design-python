"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. row and col are stored on the shared glyph, so placing the second "a"
#      moves the first. Position is extrinsic: keep it outside.
#   2. The pool key ignores the font, so "a" in Times returns the Arial one.
#   3. make_bold() changes the shared object for the whole document. Bold is a
#      different glyph.
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Glyph:
    char: str
    font: str


class GlyphFactory:
    def __init__(self) -> None:
        self._pool: dict[tuple[str, str], Glyph] = {}

    def get(self, char: str, font: str) -> Glyph:
        key = (char, font)
        if key not in self._pool:
            self._pool[key] = Glyph(char, font)
        return self._pool[key]


@dataclass(frozen=True)
class PlacedGlyph:
    glyph: Glyph
    row: int
    col: int


def place(factory: GlyphFactory, text: str, font: str, row: int = 0) -> list[PlacedGlyph]:
    return [PlacedGlyph(factory.get(char, font), row, col) for col, char in enumerate(text)]


# ---------------------------------------------------------------------------
# Exercise 2: map markers
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class MarkerStyle:
    icon: str
    colour: str


class MarkerStyles:
    COLOURS = {"food": "red", "fuel": "blue"}

    def __init__(self) -> None:
        self._styles: dict[str, MarkerStyle] = {}

    def get(self, category: str) -> MarkerStyle:
        if category not in self._styles:
            self._styles[category] = MarkerStyle(f"icon-{category}" * 1000, self.COLOURS[category])
        return self._styles[category]


class Marker:
    __slots__ = ("lat", "lon", "_style")

    def __init__(self, lat: float, lon: float, style: MarkerStyle) -> None:
        self.lat = lat
        self.lon = lon
        self._style = style

    @property
    def icon(self) -> str:
        return self._style.icon

    @property
    def colour(self) -> str:
        return self._style.colour


# ---------------------------------------------------------------------------
# Exercise 3: chess pieces
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class PieceType:
    colour: str
    kind: str

    @property
    def symbol(self) -> str:
        return self.kind.upper() if self.colour == "white" else self.kind.lower()


class PieceTypes:
    def __init__(self) -> None:
        self._types: dict[tuple[str, str], PieceType] = {}

    def get(self, colour: str, kind: str) -> PieceType:
        key = (colour, kind)
        if key not in self._types:
            self._types[key] = PieceType(colour, kind)
        return self._types[key]

    def __len__(self) -> int:
        return len(self._types)


class Board:
    BACK_ROW = "RNBQKBNR"

    def __init__(self, types: PieceTypes) -> None:
        self._types = types
        self.squares: dict[tuple[int, int], PieceType] = {}

    def setup(self) -> None:
        for col, kind in enumerate(self.BACK_ROW):
            self.squares[(0, col)] = self._types.get("white", kind)
            self.squares[(1, col)] = self._types.get("white", "P")
            self.squares[(6, col)] = self._types.get("black", "P")
            self.squares[(7, col)] = self._types.get("black", kind)

    def move(self, start: tuple[int, int], end: tuple[int, int]) -> None:
        if start not in self.squares:
            raise ValueError(f"no piece on {start}")
        self.squares[end] = self.squares.pop(start)


def main() -> None:
    print("Exercise 1: shared glyphs, separate positions")
    factory = GlyphFactory()
    first, _, last = place(factory, "aba", "Arial")
    assert first.glyph is last.glyph and (first.col, last.col) == (0, 2)
    assert factory.get("a", "Times") is not first.glyph
    print(f"  {first}\n  {last}")

    print("\nExercise 2: one style per category")
    styles = MarkerStyles()
    markers = [Marker(i, i, styles.get("food" if i % 2 else "fuel")) for i in range(1000)]
    assert len({id(m.icon) for m in markers}) == 2 and markers[1].colour == "red"
    try:
        markers[0].colour = "green"
    except AttributeError as error:
        print(f"  blocked: {error}")

    print("\nExercise 3: 100 boards, 12 piece types")
    types = PieceTypes()
    boards = [Board(types) for _ in range(100)]
    for board in boards:
        board.setup()
    boards[0].move((1, 4), (3, 4))
    assert len(types) == 12 and (1, 4) in boards[1].squares and len(boards[0].squares) == 32
    print(f"  types={len(types)}, first row: {''.join(boards[0].squares[(0, c)].symbol for c in range(8))}")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. Intrinsic and extrinsic state?
   Intrinsic state is the same for many objects and never changes, like a
   glyph's shape. Extrinsic state differs per use, like its position. Share
   the first, and keep the second outside the shared object.

2. Why immutable?
   Many objects point to the same flyweight. A change made through one would
   appear in all of them.

3. Flyweight vs Singleton?
   A singleton has one instance in total. A flyweight pool has one instance
   per distinct value, for example one per species and colour. Singletons may
   also have changing state; flyweights must not.

4. When is it not worth it?
   With a few thousand small objects, or when little is really shared. It
   adds a factory and splits an object in two, so I'd want a measured memory
   problem first.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

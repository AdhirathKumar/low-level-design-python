# Chess / Snake & Ladder — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Chess / Snake & Ladder in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in chess moves

*Tests: movement rules and turns.*

Find **at least 4** problems. Squares are `(row, column)`, from 0 to 7.

```python
class Piece:
    def __init__(self, colour, kind, position):
        self.colour, self.kind, self.position = colour, kind, position

class Board:
    def __init__(self, pieces):
        self.squares = {p.position: p for p in pieces}

    def can_move(self, piece, end):
        r, c = piece.position
        dr, dc = end[0] - r, end[1] - c
        if piece.kind == "rook":
            return dr == 0 or dc == 0
        if piece.kind == "knight":
            return abs(dr) + abs(dc) == 3
        if piece.kind == "pawn":
            return dc == 0 and dr == 1
        return False

    def move(self, start, end):
        piece = self.squares[start]
        if self.can_move(piece, end):
            self.squares[end] = piece
            del self.squares[start]
            return True
        return False
```

> Hint: put a piece between a rook and its target. Move a knight by (3, 0). Move a black pawn. Capture your own piece. Move the same piece twice.

---

## Exercise 2 — Refactor piece rules into data

*Tests: replacing `if` chains with a hierarchy.*

```python
def reachable(kind, row, col):
    result = set()
    for r in range(8):
        for c in range(8):
            dr, dc = abs(r - row), abs(c - col)
            if (dr, dc) == (0, 0):
                continue
            if kind == "rook" and (dr == 0 or dc == 0):
                result.add((r, c))
            elif kind == "bishop" and dr == dc:
                result.add((r, c))
            elif kind == "queen" and (dr == dc or dr == 0 or dc == 0):
                result.add((r, c))
            elif kind == "king" and max(dr, dc) == 1:
                result.add((r, c))
            elif kind == "knight" and {dr, dc} == {1, 2}:
                result.add((r, c))
    return result
```

Refactor so that:
1. Each piece is described by its directions and its reach. The walking code exists once.
2. The results on an empty board stay the same for all 64 squares.
3. Pieces can be blocked: pass a set of occupied squares. A blocker itself is reachable; the squares behind it aren't.
4. Add an "archbishop" (bishop + knight) in a few lines.

---

## Exercise 3 — Build Snake & Ladder

*Tests: a complete small game.*

1. `Board(size, jumps)`: `jumps` maps a start square to an end square. Going down is a snake, going up is a ladder. Invalid jumps are refused: outside the board, from the last square, or starting where another one ends.
2. Any number of players (at least 2) take turns with one die.
3. The exact number is needed to land on the last square. Otherwise the player stays.
4. A 6 gives another turn. Three sixes in a row lose the turn, and the player goes back to where the turn started.
5. The die is passed in, so tests can control it. `play()` returns the winner, and there's a log of turns.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. Which class decides whether a move is legal, and why isn't it the piece?
2. How do you detect checkmate?
3. How would you add castling?
4. In Snake & Ladder, do you need a `Snake` and a `Ladder` class?

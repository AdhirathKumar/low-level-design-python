# Chess / Snake & Ladder

**Phase 4 · Weeks 7–8 — Intermediate Problems** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The problem

Two board games come up often. **Snake & Ladder** is the warm-up: you build it in Exercise 3. **Chess** is the bigger one, and these notes are about it.

1. Two players take turns on an 8×8 board.
2. Each piece moves by its own rules. Pieces can't jump, except the knight.
3. A move that leaves your own king attacked is illegal.
4. The game detects check, checkmate and stalemate.
5. Moves can be undone.

**Out of scope:** castling, en passant, promotion, clocks, a computer opponent.

> **Stop here and try it first.** Design and code it yourself in `practice/`, for 60 to 90 minutes. Then read on and compare. You'll learn far more from the differences than from reading the answer.

## Questions to ask first

- Are special moves needed? *(Not at first. The design should have room for them.)*
- Two people on one machine, or online? *(One machine.)*
- Do we need undo or a move history? *(Yes.)*

## Finding the classes

| Class | Responsibility |
|---|---|
| `Piece` and subclasses | Where *could* I go from here, ignoring the king's safety? |
| `Board` | What's on each square; applies and reverses moves |
| `Move` | From, to, and what was captured |
| `Game` | Whose turn it is, legal moves, check, mate, history |

```mermaid
classDiagram
    Game o-- Board
    Game o-- Move : history
    Board o-- Piece
    Piece <|-- Rook
    Piece <|-- Bishop
    Piece <|-- Queen
    Piece <|-- Knight
    Piece <|-- King
    Piece <|-- Pawn
```

This is one of the few problems where a class hierarchy fits: a rook truly *is a* piece, and the board can treat all pieces alike.

## The key decisions

**Directions as data.** Rook, bishop and queen do the same thing, *slide until blocked*, in different directions:

```python
class Rook(SlidingPiece):
    directions = ((0, 1), (0, -1), (1, 0), (-1, 0))
```

**Two levels of legality.** A piece knows its own movement (*pseudo-legal* moves). Only the game knows whether the move exposes the king. Don't put that into pieces.

**Test by trying.** To check a move: apply it, see if the king is attacked, and undo it. That needs a reliable undo, which also gives you the undo feature.

**Checkmate and stalemate are the same question:** the player has no legal move. If the king is attacked it's mate, otherwise stalemate.

**Check the core:** close this file and explain the two levels of legality.

---

## Going deeper

### Follow-ups to expect

- **Castling, en passant, promotion:** these need history ("has the king moved?"). Make `Move` responsible for applying and undoing itself (Command), with subclasses for the special ones.
- **A clock:** the game tells a `Clock` when the turn changes.
- **Online play:** the server owns the `Game` and checks every move. Never trust the client.
- **A computer player:** a `Player` interface whose `choose_move(game)` is implemented by a human or an engine.

### Common mistakes

- One `is_valid_move` with an `if` per piece type.
- Each piece storing its position *and* the board storing it too. The two get out of step; here only the board knows.
- Forgetting that pawns capture differently from how they move.

### Snake & Ladder in one paragraph

`Dice`, `Board`, `Player` and `Game`. Snakes and ladders are the same thing: a **jump** from one square to another, so a `dict[int, int]` is enough. Pass the dice in, so that tests can control the rolls. Check that no jump starts where another ends, or decide what should happen.

### As a FastAPI service

`POST /games/{id}/moves`, with updates to the other player over a WebSocket. Reject a move with `409` if it isn't that player's turn.

## Self-check

- [ ] Can I explain why pieces don't check the king's safety?
- [ ] Can I add a new piece without editing `Board` or `Game`?
- [ ] Can I explain how checkmate is detected?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in chess moves
2. Refactor piece rules into data
3. Build Snake & Ladder
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

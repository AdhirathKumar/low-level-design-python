# Command

**Phase 2 · Week 4 — Behavioral Patterns** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

**Command turns an action into an object.** Once "add this text" is an object, you can store it, queue it, log it, and undo it.

## Start from what you know: background jobs

```python
queue.enqueue(send_email, user_id=42)
```

You don't send the email now. You create a description of the work, and a worker runs it later. Celery tasks are commands.

## Step 1 — The interface

```python
class Command(ABC):
    @abstractmethod
    def execute(self) -> None: ...

    @abstractmethod
    def undo(self) -> None: ...
```

## Step 2 — A command knows its target and its arguments

```python
class Document:                               # the receiver: does the real work
    def __init__(self):
        self.text = ""

class Append(Command):
    def __init__(self, document: Document, addition: str):
        self._document = document
        self._addition = addition

    def execute(self) -> None:
        self._document.text += self._addition

    def undo(self) -> None:
        self._document.text = self._document.text[:-len(self._addition)]
```

## Step 3 — The invoker keeps the history

```python
class Editor:
    def __init__(self):
        self._done: list[Command] = []
        self._undone: list[Command] = []

    def run(self, command: Command) -> None:
        command.execute()
        self._done.append(command)
        self._undone.clear()                  # a new action ends the redo chain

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
```

`Editor` can undo any command, including ones written next year.

**Two stacks:** undo moves a command from *done* to *undone*; redo moves it back.

## The four roles

| Role | Here | Job |
|---|---|---|
| Command | `Append` | Describes one action |
| Receiver | `Document` | Does the real work |
| Invoker | `Editor` | Runs commands, keeps the history |
| Client | `main()` | Creates commands |

**Check the core:** close this file and write a light switch with undo and redo.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### Undo needs saved state

Some actions can't be reversed by calculation. "Set the title to X" must remember the old title, and it must do so in `execute()`, not in `__init__`, because the title may change in between.

### Macro commands

A command that holds a list of commands runs them in order and undoes them **in reverse**. That's Composite applied to commands. If one step fails, undo the ones that ran.

### When a function is enough

No undo, no logging, no queue? Use a function, or `functools.partial(send, user, text)`.

### Common mistakes

- Not clearing the redo stack after a new command.
- Capturing old state in the constructor.
- Business logic in the command that belongs in the receiver.

### In interviews

- Uses: text editors, remote controls, transactions, job queues, move history in chess.
- "Add undo/redo" is one of the most common follow-ups. Two stacks of commands is the answer.

### Command vs Memento

Command stores *how to reverse* the action. Memento stores *a copy of the state*. Commands use less memory; mementos are simpler when reversing is hard.

### FastAPI connection

A job queue endpoint that stores `{"type": "resize", "args": {...}}` is saving commands. Keep them small and serialisable: ids, not whole objects.

## Self-check

- [ ] Can I name the four roles?
- [ ] Can I implement undo and redo with two stacks?
- [ ] Can I explain when to capture the old state?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a drawing app
2. Refactor a remote control
3. Build bank transactions with rollback
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

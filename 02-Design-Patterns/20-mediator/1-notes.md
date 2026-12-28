# Mediator

**Phase 2 · Week 4 — Behavioral Patterns** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

**Mediator makes a group of objects talk through one central object instead of to each other.** Think of air traffic control: pilots talk to the tower, not to every other plane.

## Start from what you know: a chat server

In a WebSocket chat, clients don't connect to each other. Each connects to the server, and a connection manager forwards the messages:

```python
class ConnectionManager:
    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)
```

If you've done FastAPI's WebSocket tutorial, you've written a mediator.

## Step 1 — The problem: everyone knows everyone

```python
class User:
    def __init__(self, name):
        self.name = name
        self.contacts = []           # every user holds every other user

    def say(self, text):
        for other in self.contacts:
            other.receive(self.name, text)
```

With 10 users there are 90 links to maintain. A "mute" rule would need code in every user.

## Step 2 — Move the conversation into a mediator

```python
class ChatRoom:                                  # the mediator
    def __init__(self):
        self._users: dict[str, "User"] = {}

    def join(self, user: "User") -> None:
        self._users[user.name] = user
        user.room = self

    def send(self, sender: str, text: str) -> None:
        for name, user in self._users.items():
            if name != sender:
                user.receive(sender, text)

class User:                                      # a colleague
    def __init__(self, name: str):
        self.name = name
        self.room: ChatRoom | None = None

    def say(self, text: str) -> None:
        self.room.send(self.name, text)          # knows only the room

    def receive(self, sender: str, text: str) -> None:
        print(f"{self.name} got '{text}' from {sender}")
```

## Step 3 — Rules now have a home

Muting, private messages, rate limits: they all go in `ChatRoom.send`. `User` doesn't change.

```mermaid
flowchart LR
    A[Asha] <--> R((ChatRoom))
    B[Ravi] <--> R
    C[Mira] <--> R
```

## When to use it

| Sign | Pattern |
|---|---|
| Many objects that all need to coordinate | Mediator |
| One object announces, others react | Observer |
| Callers need a simpler way into a subsystem | Facade |

**Check the core:** close this file and write an air traffic tower that lets one plane land at a time.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### Mediator vs Observer

- **Observer** spreads information; the subject doesn't decide what happens next.
- **Mediator** contains the *rules* of the interaction: who hears what, and when.

They're often combined: colleagues send events, and the mediator observes and reacts.

### Mediator vs Facade

With a facade, the subsystems don't know about it. With a mediator, the colleagues know it and call it.

### The cost

All the complexity you removed ends up in the mediator. If it grows into a "god class", split it by topic: seating rules in one, orders in another.

### Common mistakes

- **Colleagues that still keep references to each other.** Then you have both kinds of coupling.
- **Work that belongs to a colleague done in the mediator.** It should coordinate, not compute.

### In interviews

- Uses: chat rooms, auctions, air traffic, smart-home hubs, UI forms where fields affect each other.
- A chess `Game` class is one: pieces don't talk to each other; the game enforces turns.

### FastAPI connection

With several worker processes, an in-memory `ConnectionManager` reaches only its own clients. Put Redis pub/sub behind it, so that every worker forwards every message.

## Self-check

- [ ] Can I explain how the number of links changes?
- [ ] Can I explain Mediator vs Observer vs Facade?
- [ ] Do I know the main risk of this pattern?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in an air traffic tower
2. Refactor form fields that know each other
3. Build an auction house
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

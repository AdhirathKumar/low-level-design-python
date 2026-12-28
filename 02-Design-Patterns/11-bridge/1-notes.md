# Bridge

**Phase 2 · Week 3 — Structural Patterns** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

**Bridge splits one class hierarchy that varies in two ways into two separate ones, connected by a "has a".** Then each side can grow on its own.

It's planned composition: Phase 1's "class explosion" fix, given a name.

## Start from what you know: message type × channel

You send **alerts** and **reminders**, by **email** and **SMS**. With inheritance:

```text
Notification
├── EmailAlert
├── SmsAlert
├── EmailReminder
└── SmsReminder
```

Add Slack: 2 more classes. Add a "receipt" type: 3 more. Types × channels.

## Step 1 — Find the two dimensions

- **What** is being said: alert, reminder (the *abstraction* side).
- **How** it's delivered: email, SMS (the *implementation* side).

## Step 2 — One hierarchy for each

```python
class Channel(ABC):                              # how
    @abstractmethod
    def deliver(self, text: str) -> str: ...

class Email(Channel):
    def deliver(self, text: str) -> str:
        return f"email: {text}"

class Sms(Channel):
    def deliver(self, text: str) -> str:
        return f"sms: {text[:20]}"

class Notification(ABC):                         # what
    def __init__(self, channel: Channel):        # the bridge
        self._channel = channel

    @abstractmethod
    def send(self, message: str) -> str: ...

class Alert(Notification):
    def send(self, message: str) -> str:
        return self._channel.deliver(f"[ALERT] {message}")

class Reminder(Notification):
    def send(self, message: str) -> str:
        return self._channel.deliver(f"Don't forget: {message}")
```

## Step 3 — Combine freely

```python
Alert(Sms()).send("server down")
Reminder(Email()).send("standup at 10")
```

Types + channels, instead of types × channels. Slack is one class.

```mermaid
classDiagram
    Notification o-- Channel : bridge
    Notification <|-- Alert
    Notification <|-- Reminder
    Channel <|-- Email
    Channel <|-- Sms
```

## When to use it

| Sign | Example |
|---|---|
| Class names combine two ideas | `RedCircle`, `PdfInvoice`, `WindowsButton` |
| Both sides will keep growing | Devices and remotes, reports and formats |
| Only one side varies | Use Strategy: it's simpler |

**Check the core:** close this file and split `RedCircle, BlueCircle, RedSquare, BlueSquare` into two hierarchies.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### Bridge vs Strategy

The code looks almost the same. The difference is intent:

- **Strategy:** one class with a replaceable *algorithm*.
- **Bridge:** two *hierarchies*, designed up front to vary separately.

### Bridge vs Adapter

An adapter joins two things that already exist and don't fit. A bridge is designed before the code exists, so that the two sides never get tangled.

### Keep the implementation interface low-level

`Channel.deliver(text)` is a basic operation; `Notification` builds richer behaviour from it. If the implementation needs to know which kind of notification it has, the split is in the wrong place.

### Common mistakes

- **Leaking one side into the other:** `if isinstance(channel, Sms)` inside `Alert`.
- **Splitting too early,** when only one combination exists.

### In interviews

- The classic example is remotes and devices: `BasicRemote` and `AdvancedRemote`, `TV` and `Radio`.
- Say "these vary independently, so I'll compose them". Naming the pattern is a bonus.

### FastAPI connection

Report endpoints often have this shape: report type × output format (JSON, CSV, PDF). Two small hierarchies beat a `SalesCsvReport` class per combination.

## Self-check

- [ ] Can I spot two dimensions hiding in a list of class names?
- [ ] Can I explain Bridge vs Strategy vs Adapter?
- [ ] Can I say why the class count drops?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a remote control
2. Refactor a class explosion
3. Build a drawing tool
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

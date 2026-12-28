# Factory Method

**Phase 2 · Week 2 — Creational Patterns** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

**A factory puts the "which class do I create?" decision in one place.** Callers ask for what they need and get back an object that fits an interface, without naming the concrete class.

## Start from what you know: choosing an implementation from config

```python
def send_welcome(user, settings):
    if settings.channel == "email":
        notifier = EmailNotifier(settings.smtp_host)
    elif settings.channel == "sms":
        notifier = SmsNotifier(settings.sms_key)
    notifier.send(user, "Welcome!")
```

Now the password-reset code needs the same `if/elif`. So does billing. Add WhatsApp and you edit all three.

## Step 1 — Move creation into one function

```python
def create_notifier(channel: str) -> Notifier:
    if channel == "email":
        return EmailNotifier()
    if channel == "sms":
        return SmsNotifier()
    raise ValueError(f"unknown channel: {channel}")
```

This is a **simple factory**. Often it's enough.

## Step 2 — Replace the `if` chain with a registry

```python
NOTIFIERS: dict[str, type[Notifier]] = {
    "email": EmailNotifier,
    "sms": SmsNotifier,
}

def create_notifier(channel: str) -> Notifier:
    try:
        return NOTIFIERS[channel]()          # classes are values you can store
    except KeyError:
        raise ValueError(f"unknown channel: {channel}") from None
```

A new channel is one new line. This is the version you'll use most in Python.

## Step 3 — The textbook Factory Method

In the original pattern, a parent class holds the workflow, and **subclasses decide what gets created**:

```python
class Exporter(ABC):
    def export(self, rows: list[str]) -> str:    # the shared workflow
        document = self.create_document()        # the factory method
        for row in rows:
            document.add(row)
        return document.render()

    @abstractmethod
    def create_document(self) -> Document: ...

class PdfExporter(Exporter):
    def create_document(self) -> Document:
        return PdfDocument()
```

`export()` never mentions PDF.

```mermaid
classDiagram
    Exporter <|-- PdfExporter
    Exporter <|-- HtmlExporter
    Document <|-- PdfDocument
    Document <|-- HtmlDocument
    Exporter ..> Document : create_document()
```

## Which version when

| Situation | Use |
|---|---|
| Pick a class from a string or enum | Registry `dict` |
| A shared workflow where one step is "create the thing" | Factory Method |
| Another way to build the *same* class | `@classmethod`, e.g. `from_dict` |
| Only one class, no choice to make | Just call the class |

**Check the core:** close this file and write a registry factory, then the subclass version.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### A registry that fills itself

```python
PARSERS = {}

def register(extension):
    def decorator(cls):
        PARSERS[extension] = cls
        return cls
    return decorator

@register("csv")
class CsvParser: ...
```

Each class registers itself, much like `@app.get` registers a route. The catch: the module must be imported for the registration to happen.

### Classes that need different arguments

Store functions instead of classes: `{"email": lambda: EmailNotifier(settings.smtp_host)}`.

### Common mistakes

- **Returning `None` for unknown names.** The error appears later, somewhere else. Raise straight away.
- **Callers checking the type they got back.** Then the interface is missing something.
- **Storing instances by accident.** `{"sms": SmsNotifier()}` shares one object. That's fine if it has no state, and a bug if it does.

### In interviews

- Typical use: `VehicleFactory`, `PieceFactory`, `NotificationFactory`.
- Name the principle: adding a type doesn't edit existing callers (open/closed).
- Know the difference: a *simple factory* is a function with a choice; *Factory Method* leaves the choice to subclasses.

### FastAPI connection

A dependency such as `get_storage()` that returns `S3Storage` or `LocalStorage` depending on settings is a factory.

## Self-check

- [ ] Can I explain what problem a factory solves?
- [ ] Can I write a registry-based factory with a clear error for unknown names?
- [ ] Can I explain simple factory vs Factory Method?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a vehicle factory
2. Refactor repeated creation logic
3. Build a level generator
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

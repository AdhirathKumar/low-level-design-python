"""Factory Method in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

from abc import ABC, abstractmethod


# Demo 1 (Steps 1 and 2): a registry factory.
class Notifier(ABC):
    @abstractmethod
    def send(self, user: str, message: str) -> str: ...


class EmailNotifier(Notifier):
    def send(self, user: str, message: str) -> str:
        return f"email to {user}: {message}"


class SmsNotifier(Notifier):
    def send(self, user: str, message: str) -> str:
        return f"sms to {user}: {message}"


NOTIFIERS: dict[str, type[Notifier]] = {"email": EmailNotifier, "sms": SmsNotifier}


def create_notifier(channel: str) -> Notifier:
    try:
        return NOTIFIERS[channel]()
    except KeyError:
        raise ValueError(f"unknown channel: {channel}") from None


# Demo 2 (Step 3): subclasses decide what gets created.
class Document(ABC):
    def __init__(self) -> None:
        self._rows: list[str] = []

    def add(self, row: str) -> None:
        self._rows.append(row)

    @abstractmethod
    def render(self) -> str: ...


class HtmlDocument(Document):
    def render(self) -> str:
        return "".join(f"<p>{row}</p>" for row in self._rows)


class MarkdownDocument(Document):
    def render(self) -> str:
        return " ".join(f"- {row}" for row in self._rows)


class Exporter(ABC):
    def export(self, rows: list[str]) -> str:
        document = self.create_document()
        for row in rows:
            document.add(row)
        return document.render()

    @abstractmethod
    def create_document(self) -> Document: ...


class HtmlExporter(Exporter):
    def create_document(self) -> Document:
        return HtmlDocument()


class MarkdownExporter(Exporter):
    def create_document(self) -> Document:
        return MarkdownDocument()


def main() -> None:
    print("Demo 1: the caller never names a class")
    for channel in ("email", "sms", "pigeon"):
        try:
            print(f"  {create_notifier(channel).send('asha', 'Welcome!')}")
        except ValueError as error:
            print(f"  {error}")

    print("\nDemo 2: one export() workflow, two documents")
    for exporter in (HtmlExporter(), MarkdownExporter()):
        print(f"  {exporter.export(['one', 'two'])}")


if __name__ == "__main__":
    main()

"""Bridge in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

from abc import ABC, abstractmethod


# How it's delivered.
class Channel(ABC):
    @abstractmethod
    def deliver(self, text: str) -> str: ...


class Email(Channel):
    def deliver(self, text: str) -> str:
        return f"email: {text}"


class Sms(Channel):
    def deliver(self, text: str) -> str:
        return f"sms: {text[:20]}"


# What is being said. It holds a channel: that link is the bridge.
class Notification(ABC):
    def __init__(self, channel: Channel) -> None:
        self._channel = channel

    @abstractmethod
    def send(self, message: str) -> str: ...


class Alert(Notification):
    def send(self, message: str) -> str:
        return self._channel.deliver(f"[ALERT] {message}")


class Reminder(Notification):
    def send(self, message: str) -> str:
        return self._channel.deliver(f"Don't forget: {message}")


# Growing one side doesn't touch the other.
class Slack(Channel):
    def deliver(self, text: str) -> str:
        return f"slack: {text}"


def main() -> None:
    print("Demo: 2 kinds + 3 channels = 5 classes, 6 combinations")
    for kind in (Alert, Reminder):
        for channel in (Email(), Sms(), Slack()):
            print(f"  {kind.__name__:<8} {kind(channel).send('standup at 10')}")


if __name__ == "__main__":
    main()

"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

from collections.abc import Callable
from dataclasses import dataclass, field
from string import Formatter


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. A failure in one channel repeats all of them, so channels that worked
#      get the message again.
#   2. After three failures it returns normally: the message is lost and
#      nobody knows.
#   3. Every exception is retried, also bugs and permanent errors. A user
#      without preferences causes a KeyError that's silently retried too.
#   4. The caller waits during sending and sleeping.
#   5. sent_ids is a list, which gets slower as it grows. It's also only
#      updated on success, so a retry by the caller sends duplicates.
# ---------------------------------------------------------------------------
class TemporaryError(Exception):
    pass


Send = Callable[[str, str], None]


@dataclass
class Delivery:
    message_id: str
    channel: str
    user: str
    text: str
    attempts: int = 0


class Notifier:
    MAX_ATTEMPTS = 3

    def __init__(self, channels: dict[str, Send], preferences: dict[str, list[str]]) -> None:
        self._channels = channels
        self._preferences = preferences
        self._seen: set[str] = set()
        self._pending: list[Delivery] = []
        self.failed: list[Delivery] = []

    def notify(self, message_id: str, user: str, text: str) -> None:
        if message_id not in self._seen:
            self._seen.add(message_id)
            names = self._preferences.get(user, [])
            self._pending += [Delivery(message_id, name, user, text) for name in names]

    def work(self) -> None:
        """One round of a background worker. The example adds waiting times."""
        round_, self._pending = self._pending, []
        for delivery in round_:
            delivery.attempts += 1
            try:
                self._channels[delivery.channel](delivery.user, delivery.text)
            except TemporaryError:
                again = delivery.attempts < self.MAX_ATTEMPTS
                (self._pending if again else self.failed).append(delivery)


# ---------------------------------------------------------------------------
# Exercise 2: templates as data
# ---------------------------------------------------------------------------
# (kind, language) -> channel -> text. "default" is used for other channels.
TEMPLATES: dict[tuple[str, str], dict[str, str]] = {
    ("shipped", "en"): {
        "email": "Subject: On its way\n\nHi {name}, order {order} has shipped.",
        "default": "Order {order} shipped",
        "push": "{order} shipped",
    },
    ("otp", "en"): {
        "email": "Subject: Your code\n\nHi {name}, your code is {code}.",
        "default": "Code: {code}",
    },
    ("otp", "hi"): {"default": "Aapka code hai {code}"},
}
MAX_LENGTH = {"sms": 30}


class MissingData(Exception):
    pass


def build(kind: str, channel: str, data: dict[str, str], language: str = "en") -> str:
    texts = TEMPLATES.get((kind, language)) or TEMPLATES.get((kind, "en"))
    if texts is None:
        raise ValueError(f"no template for {kind!r}")
    template = texts.get(channel, texts["default"])
    fields = {name for _, name, _, _ in Formatter().parse(template) if name}
    if missing := sorted(fields - data.keys()):
        raise MissingData(f"{kind}/{channel} needs {missing}")
    text = template.format(**data)
    limit = MAX_LENGTH.get(channel, len(text))
    return text if len(text) <= limit else text[:limit - 3] + "..."


# ---------------------------------------------------------------------------
# Exercise 3: digests and quiet hours
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class QuietHours:
    start: int
    end: int

    def next_allowed(self, time: float) -> float:
        hour = time % 24
        midnight = time - hour
        if self.start <= self.end:
            return midnight + self.end if self.start <= hour < self.end else time
        if hour >= self.start:                 # in the evening: until tomorrow
            return midnight + 24 + self.end
        return midnight + self.end if hour < self.end else time


@dataclass
class Batch:
    due: float
    texts: list[str] = field(default_factory=list)

    def combined(self) -> str:
        if len(self.texts) == 1:
            return self.texts[0]
        return f"{len(self.texts)} updates: {', '.join(self.texts)}"


class Digest:
    def __init__(self, window: float, quiet: QuietHours) -> None:
        self._window = window
        self._quiet = quiet
        self._batches: dict[str, Batch] = {}

    def add(self, user: str, text: str, now: float, urgent: bool = False) -> str | None:
        if urgent:
            return text
        if user not in self._batches:
            self._batches[user] = Batch(self._quiet.next_allowed(now + self._window))
        self._batches[user].texts.append(text)
        return None

    def due(self, now: float) -> dict[str, str]:
        ready = [user for user, batch in self._batches.items() if batch.due <= now]
        return {user: self._batches.pop(user).combined() for user in ready}


def main() -> None:
    print("Exercise 1: each channel on its own")
    log: list[str] = []
    problems = {"push": 1, "sms": 99}

    def channel(name: str) -> Send:
        def send(user: str, text: str) -> None:
            if problems.get(name, 0) > 0:
                problems[name] -= 1
                raise TemporaryError(name)
            log.append(name)
        return send

    notifier = Notifier({n: channel(n) for n in ("email", "push", "sms")}, {"asha": ["email", "push", "sms"]})
    notifier.notify("m1", "asha", "hi")
    notifier.notify("m1", "asha", "hi")
    notifier.notify("m2", "nobody", "hi")
    for _ in range(4):
        notifier.work()
    assert log == ["email", "push"] and [d.channel for d in notifier.failed] == ["sms"]
    print(f"  sent once each: {log}, failed: {[(d.channel, d.attempts) for d in notifier.failed]}")

    print("\nExercise 2: templates")
    data = {"name": "Asha", "order": "A-1000000000000000000000", "code": "42"}
    for kind, name, language in (("shipped", "sms", "en"), ("shipped", "push", "hi"), ("otp", "whatsapp", "hi")):
        print(f"  {kind}/{name}/{language}: {build(kind, name, data, language)}")
    try:
        build("shipped", "email", {})
    except MissingData as error:
        print(f"  {error}")

    print("\nExercise 3: digest with quiet hours")
    quiet = QuietHours(22, 7)
    assert [quiet.next_allowed(t) for t in (21, 22, 25, 31, 12)] == [21, 31, 31, 31, 12]
    assert QuietHours(13, 15).next_allowed(38) == 39
    digest = Digest(window=2, quiet=quiet)
    for text, now in (("a", 19), ("b", 20), ("c", 20.5)):
        digest.add("asha", text, now)
    digest.add("ravi", "late", 21)
    assert digest.add("ravi", "alarm", 23, urgent=True) == "alarm"
    print(f"  21:00 {digest.due(21)}")
    assert digest.due(30.9) == {}
    print(f"  07:00 {digest.due(31)}")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. Push is down for a minute?
   Push deliveries fail with a temporary error and go back into the queue
   with a growing delay. Email and SMS aren't affected. When push works
   again, the next attempt succeeds. If all attempts are used up, the
   delivery goes to the dead-letter list.

2. Which errors should be retried?
   Those that may go away: timeouts, connection problems, "too many
   requests", server errors. Not those that won't: an invalid address, a
   rejected message or a bug in my code.

3. Exactly once?
   Not with an outside provider. If I crash between sending and recording
   it, I can't know whether it was sent. I choose at-least-once, avoid
   duplicates by id on my side, and pass the id to the provider.

4. Adding WhatsApp?
   A new Channel class and, if wanted, its own templates. Users can choose it
   in their preferences. The service, queue and retry code don't change.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

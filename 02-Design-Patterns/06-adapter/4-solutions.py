"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

from abc import ABC, abstractmethod
from collections.abc import Iterator
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. It returns Fahrenheit, not Celsius.
#   2. It returns a string, not a number.
#   3. An unknown city raises KeyError instead of WeatherUnavailable.
#   Also: it inherits from AcmeWeather, so callers can still use lookup() and
#   api_key. Hold the client instead.
# ---------------------------------------------------------------------------
class WeatherUnavailable(Exception):
    pass


class AcmeWeather:
    def __init__(self, api_key: str) -> None:
        self.api_key = api_key

    def lookup(self, place: str) -> dict[str, str]:
        data = {"DELHI": {"temp_f": "104"}}
        return data[place]


class WeatherAdapter:
    def __init__(self, client: AcmeWeather) -> None:
        self._client = client

    def temperature(self, city: str) -> float:
        try:
            fahrenheit = float(self._client.lookup(city.upper())["temp_f"])
        except (KeyError, ValueError) as error:
            raise WeatherUnavailable(f"no reading for {city}") from error
        return (fahrenheit - 32) * 5 / 9


# ---------------------------------------------------------------------------
# Exercise 2: SMS adapters
# ---------------------------------------------------------------------------
class Twilio:
    def messages_create(self, to: str, body: str) -> dict[str, str]:
        return {"sid": f"tw-{to}", "status": "queued"}


class Msg91:
    def push(self, payload: dict[str, str]) -> str:
        return f"91|{payload['mobiles']}|ok"


@dataclass(frozen=True)
class Receipt:
    provider: str
    reference: str


class SmsSender(ABC):
    @abstractmethod
    def send(self, phone: str, text: str) -> Receipt:
        """Send to a 10-digit Indian mobile number."""


class TwilioAdapter(SmsSender):
    def __init__(self, client: Twilio) -> None:
        self._client = client

    def send(self, phone: str, text: str) -> Receipt:
        response = self._client.messages_create(to=f"+91{phone}", body=text)
        return Receipt("twilio", response["sid"])


class Msg91Adapter(SmsSender):
    def __init__(self, client: Msg91) -> None:
        self._client = client

    def send(self, phone: str, text: str) -> Receipt:
        response = self._client.push({"mobiles": f"91{phone}", "text": text})
        return Receipt("msg91", response.split("|")[1])


class FakeSender(SmsSender):
    def __init__(self) -> None:
        self.sent: list[tuple[str, str]] = []

    def send(self, phone: str, text: str) -> Receipt:
        self.sent.append((phone, text))
        return Receipt("fake", str(len(self.sent)))


def send_otp(sender: SmsSender, phone: str, code: str) -> Receipt:
    return sender.send(phone, f"Your code is {code}")


# ---------------------------------------------------------------------------
# Exercise 3: unified log source
# ---------------------------------------------------------------------------
class SyslogReader:
    def lines(self) -> list[str]:
        return ["2026-01-02 ERROR disk full", "2026-01-01 INFO started"]


class JsonLogApi:
    def fetch(self, page: int) -> list[dict[str, str]]:
        pages = {1: [{"ts": "2026-01-03", "lvl": "warn", "msg": "slow"}], 2: []}
        return pages[page]


@dataclass(frozen=True)
class LogEntry:
    day: str
    level: str
    message: str


class LogSource(ABC):
    @abstractmethod
    def entries(self) -> Iterator[LogEntry]: ...


class SyslogAdapter(LogSource):
    def __init__(self, reader: SyslogReader) -> None:
        self._reader = reader

    def entries(self) -> Iterator[LogEntry]:
        for line in self._reader.lines():
            day, level, message = line.split(" ", 2)
            yield LogEntry(day, level, message)


class JsonLogAdapter(LogSource):
    LEVELS = {"warn": "WARNING"}

    def __init__(self, api: JsonLogApi) -> None:
        self._api = api

    def entries(self) -> Iterator[LogEntry]:
        page = 1
        while rows := self._api.fetch(page):
            for row in rows:
                level = self.LEVELS.get(row["lvl"], row["lvl"].upper())
                yield LogEntry(row["ts"], level, row["msg"])
            page += 1


def merged(sources: list[LogSource]) -> list[LogEntry]:
    return sorted((e for source in sources for e in source.entries()), key=lambda e: e.day)


def main() -> None:
    print("Exercise 1: Celsius, as a number, with our own error")
    weather = WeatherAdapter(AcmeWeather("key"))
    assert weather.temperature("Delhi") == 40.0
    print(f"  Delhi: {weather.temperature('Delhi')}")
    try:
        weather.temperature("Paris")
    except WeatherUnavailable as error:
        print(f"  {error}")

    print("\nExercise 2: one send_otp, any provider")
    fake = FakeSender()
    for sender in (TwilioAdapter(Twilio()), Msg91Adapter(Msg91()), fake):
        print(f"  {send_otp(sender, '9800000000', '1234')}")
    assert fake.sent == [("9800000000", "Your code is 1234")]

    print("\nExercise 3: merged logs")
    for entry in merged([JsonLogAdapter(JsonLogApi()), SyslogAdapter(SyslogReader())]):
        print(f"  {entry.day} {entry.level:<7} {entry.message}")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. What does an adapter do?
   It wraps a class that does the right job with the wrong interface, and
   translates between it and the interface my code expects. I need one when I
   can't change the class, which is typical for third-party libraries.

2. Adapter vs Facade vs Decorator?
   Adapter changes an interface so that it fits. Facade gives a simpler
   interface over several classes. Decorator keeps the same interface and
   adds behaviour.

3. Why hold the client instead of inheriting?
   Inheriting exposes all of the client's methods, so callers can bypass the
   adapter. Holding it hides them, and lets tests pass in a fake client.

4. What should never go into an adapter?
   Business rules. An adapter only translates names, units, formats and
   errors. A rule placed there applies to one provider and is missing from
   the others.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

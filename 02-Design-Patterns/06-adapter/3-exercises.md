# Adapter — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Adapter in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a weather adapter

*Tests: incomplete translation.*

Our interface promises: `temperature(city)` returns **Celsius** as a number, and raises `WeatherUnavailable` if anything goes wrong. Find **at least 3** problems.

```python
class WeatherUnavailable(Exception):
    pass

class AcmeWeather:                         # third-party, can't change
    def __init__(self, api_key):
        self.api_key = api_key

    def lookup(self, place):
        data = {"DELHI": {"temp_f": "104"}}
        return data[place]

class WeatherAdapter(AcmeWeather):
    def temperature(self, city):
        reading = self.lookup(city.upper())
        return reading["temp_f"]
```

> Hint: is 104 a sensible temperature for Delhi in Celsius? What type is it? What happens for Paris?

---

## Exercise 2 — Refactor provider checks out of the caller

*Tests: moving translation into adapters.*

```python
class Twilio:
    def messages_create(self, to, body):
        return {"sid": f"tw-{to}", "status": "queued"}

class Msg91:
    def push(self, payload):
        return f"91|{payload['mobiles']}|ok"

def send_otp(provider, phone, code):
    text = f"Your code is {code}"
    if isinstance(provider, Twilio):
        response = provider.messages_create(to=f"+91{phone}", body=text)
        return response["sid"]
    elif isinstance(provider, Msg91):
        response = provider.push({"mobiles": f"91{phone}", "text": text})
        return response.split("|")[1]
```

Refactor so that:
1. `send_otp` works with an `SmsSender` interface and has no `isinstance` checks.
2. Phone number formats are handled inside the adapters.
3. Both providers return a `Receipt(provider, reference)`.
4. A test can pass a fake sender that records messages.

---

## Exercise 3 — Build a unified log source

*Tests: designing the target interface yourself.*

You have two sources you can't change:

```python
class SyslogReader:
    def lines(self):
        return ["2026-01-02 ERROR disk full", "2026-01-01 INFO started"]

class JsonLogApi:
    def fetch(self, page):
        pages = {1: [{"ts": "2026-01-03", "lvl": "warn", "msg": "slow"}], 2: []}
        return pages[page]
```

1. Define a `LogEntry(day, level, message)` value object, with upper-case levels where `warn` becomes `WARNING`.
2. Define a `LogSource` interface with `entries()`.
3. Write an adapter for each. The JSON one must follow pages until an empty one.
4. `merged(sources)` returns all entries, sorted by day, without knowing where they came from.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. What does an adapter do, and when do you need one?
2. How is it different from Facade and Decorator?
3. Why should an adapter hold the client instead of inheriting from it?
4. What should never go into an adapter?

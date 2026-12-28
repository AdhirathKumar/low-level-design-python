# Logging Framework — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Logging Framework in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a logger

*Tests: levels, failures and shared state.*

Find **at least 4** problems.

```python
LEVELS = {"debug": 1, "info": 2, "error": 3}

class Logger:
    handlers = []

    def __init__(self, name, level="info"):
        self.name = name
        self.level = level

    def add_handler(self, handler):
        self.handlers.append(handler)

    def log(self, level, message):
        text = f"[{self.name}] {level}: {message}"
        if level < self.level:
            return
        for handler in self.handlers:
            handler.write(text)

    def error(self, message):
        self.log("error", message)

    def debug(self, message):
        self.log("debug", message)
```

> Hint: which is larger, `"error"` or `"info"`? Create two loggers and give one a handler. Add a handler that raises an error in front of another one.

---

## Exercise 2 — Refactor a logging function

*Tests: splitting format, filter and destination.*

```python
import json

def write_log(message, level, target, as_json, files, sent):
    if level == "debug" and target == "alerts":
        return
    if "password" in message:
        message = "[hidden]"
    if as_json:
        line = json.dumps({"level": level, "message": message})
    else:
        line = f"{level.upper()} {message}"
    if target == "file":
        files.append(line)
    elif target == "alerts":
        sent.append(line)
    elif target == "both":
        files.append(line)
        if level != "debug":
            sent.append(line)
```

Refactor so that:
1. Hiding secrets, formatting and writing are separate, replaceable parts.
2. Secrets are hidden *once*, before any destination sees the message. Hide only the value: `password=abc123 ok` becomes `password=*** ok`.
3. Each destination has its own minimum level.
4. A new destination needs no change to existing code.

---

## Exercise 3 — Build a rotating log

*Tests: a stateful handler.*

1. `RotatingLog(storage, name, max_bytes, keep)` writes lines to `storage`, a `dict` from file name to content. That way no test needs a disk.
2. If a line would make the current file larger than `max_bytes`, rotate first: `app.log` becomes `app.log.1`, `.1` becomes `.2`, and so on. At most `keep` old files are kept.
3. A line that's larger than `max_bytes` on its own is still written whole, in its own file.
4. Sizes are bytes in UTF-8, not characters.
5. It's safe with many threads: no line is lost or cut.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. What happens between `log.info("hi")` and a line in the file?
2. Why do loggers have a level, and handlers too?
3. How do you keep logging from slowing the app down?
4. Which design patterns are in a logging framework?

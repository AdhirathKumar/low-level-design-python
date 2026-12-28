# Logging Framework

**Phase 4 · Weeks 9–10 — Advanced Problems** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The problem

Design a logging library, like Python's `logging`.

1. Levels: DEBUG, INFO, WARNING, ERROR, CRITICAL.
2. Messages can go to several places (*handlers*): the console, a file, a network service.
3. Each handler has its own level and format.
4. Loggers have names such as `app.db`, and inherit settings from `app`.
5. Logging must be safe with threads and must not slow the app down.

**Out of scope:** searching logs, configuration files.

> **Stop here and try it first.** Design and code it yourself in `practice/`, for 60 to 90 minutes. Then read on and compare. You'll learn far more from the differences than from reading the answer.

## Questions to ask first

- Can the same message go to several handlers? *(Yes.)*
- What happens if a handler fails? *(The app must carry on.)*
- May messages be lost? *(Better a lost debug line than a blocked app. Errors shouldn't get lost.)*

## Finding the classes

| Class | Responsibility |
|---|---|
| `Level` | An ordered enum |
| `Record` | One event: time, level, logger, message. Immutable |
| `Formatter` | Record → text (Strategy) |
| `Filter` | Does this record pass? |
| `Handler` | Level + formatter + destination |
| `Logger` | What the app calls; has a parent |
| `LogManager` | Creates loggers by name, one per name |

```mermaid
classDiagram
    Logger o-- Handler
    Logger --> Logger : parent
    Handler o-- Formatter
    Handler o-- Filter
    Handler <|-- StreamHandler
    Handler <|-- AsyncHandler
    AsyncHandler o-- Handler : wraps
```

## The key decisions

**Create the record once, then pass it on.** Every handler gets the same immutable `Record`, so the time is the same everywhere.

**Two level checks.** The logger's level decides if a record is created at all: that's the cheap, early exit. The handler's level decides whether *this* destination wants it.

**Names form a tree.** `app.db` passes records on to `app` and then to the root. You configure the root once, and all loggers use it. This is a **Chain of Responsibility** in which everyone gets a turn.

**A handler that fails must not break the app.** Catch the error, and report it on `stderr`.

**Slow destinations get a queue.** `AsyncHandler` wraps any other handler: it puts records into a queue, and a thread writes them. The app never waits. That's a **Decorator**.

**Check the core:** close this file and explain what the two level checks are for.

---

## Going deeper

### Compared with Python's `logging`

You've just designed it: `Logger`, `Handler`, `Formatter`, `Filter`, `LogRecord`, `QueueHandler`. In real code, use the standard library. In an interview, mentioning the similarity shows that you know it.

### Follow-ups to expect

- **Log rotation:** a file handler that starts a new file at a size or date. Exercise 3.
- **A request id in every line:** a filter that adds it from a `contextvars.ContextVar`.
- **Sampling:** a filter that lets 1 in 100 debug lines pass.
- **Structured logs:** a JSON formatter.
- **The queue is full:** drop low levels first, and count what was dropped.

### Common mistakes

- Building the text before checking the level: `log.debug("data: " + str(huge))`. Pass the arguments and format later.
- A Singleton logger without names. You can't configure parts of the app separately.
- Losing the last messages at shutdown. The queue must be emptied in `close()`.
- Adding a handler to both a logger and its parent: every line appears twice.

### Concurrency

One lock per handler. Two threads writing to the same file must not mix their lines, and different handlers shouldn't wait for each other.

### As a FastAPI service

Middleware creates a request id, stores it in a `ContextVar`, and a filter adds it to every line of that request.

## Self-check

- [ ] Can I follow a message from `log.info()` to the file?
- [ ] Can I explain why loggers form a tree?
- [ ] Can I explain what `AsyncHandler` does when the app stops?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a logger
2. Refactor a logging function
3. Build a rotating log
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

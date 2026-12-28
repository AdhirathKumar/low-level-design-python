# Decorator

**Phase 2 · Week 3 — Structural Patterns** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

**Decorator wraps an object in another object with the same interface, to add behaviour.** Because the interface doesn't change, you can stack wrappers in any combination.

## Start from what you know: middleware

```python
app.add_middleware(GZipMiddleware)
app.add_middleware(CORSMiddleware)
```

Each middleware receives a request, does its part, and passes it to the next. The route doesn't know it's wrapped, and you can add or remove layers freely.

## Step 1 — The problem: one feature per subclass

You have an `EmailNotifier`. Now you need retries, logging and rate limiting, in any combination. Subclasses would need `RetryingEmailNotifier`, `LoggingRetryingEmailNotifier` and so on, then all again for SMS.

## Step 2 — Same interface, holds another one

```python
class Notifier(ABC):
    @abstractmethod
    def send(self, message: str) -> str: ...

class EmailNotifier(Notifier):
    def send(self, message: str) -> str:
        return f"email: {message}"

class NotifierDecorator(Notifier):               # IS a Notifier
    def __init__(self, inner: Notifier):         # HAS a Notifier
        self._inner = inner

    def send(self, message: str) -> str:
        return self._inner.send(message)
```

## Step 3 — Each decorator adds one thing

```python
class WithSignature(NotifierDecorator):
    def send(self, message: str) -> str:
        return super().send(message + " -- Team")

class Shouting(NotifierDecorator):
    def send(self, message: str) -> str:
        return super().send(message.upper())

Shouting(WithSignature(EmailNotifier())).send("hi")      # 'email: HI -- Team'
WithSignature(Shouting(EmailNotifier())).send("hi")      # 'email: HI -- TEAM'
```

**Order matters:** the outermost wrapper runs first.

## Step 4 — Python's `@decorator` syntax

Python's `@` wraps *functions* in the same spirit:

```python
import functools

def logged(func):
    @functools.wraps(func)               # keep the original name and docstring
    def wrapper(*args, **kwargs):
        print(f"calling {func.__name__}")
        return func(*args, **kwargs)
    return wrapper

@logged
def add(a, b):
    return a + b
```

| | GoF Decorator | Python `@decorator` |
|---|---|---|
| Wraps | An object | A function or class |
| When | At runtime, per object | Once, when the function is defined |
| Use for | Optional layers chosen per object | The same behaviour on every call |

**Check the core:** close this file, write a two-layer object decorator, then a `@timed` function decorator.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### Decorators that take arguments

You need one more level: `retry(3)` returns the decorator.

```python
def retry(times):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(times):
                try:
                    return func(*args, **kwargs)
                except ConnectionError:
                    if attempt == times - 1:
                        raise
        return wrapper
    return decorator
```

### Decorator vs inheritance vs Proxy

- **Inheritance** fixes the combination when you write the class. **Decorator** picks it at runtime.
- **Proxy** has the same shape, but it controls access (caching, permissions), and usually creates or owns the real object.

### Common mistakes

- **Forgetting to return the inner result.** The caller gets `None`.
- **Changing the interface.** Then layers can't be stacked.
- **Catching everything in a retry,** including programming errors.
- **Leaving out `functools.wraps`,** which breaks logs, debuggers and FastAPI's signature inspection.

### In interviews

- Classic examples: coffee add-ons, pizza toppings, text formatting, input streams.
- Expect "how does this differ from Python's decorators?" Use the table above.

### FastAPI connection

`@app.get` uses the syntax but only *registers* the function. Middleware is the real pattern. When you write your own route decorator, `functools.wraps` is essential, because FastAPI reads the function's signature.

## Self-check

- [ ] Can I explain "is a and has a" for a decorator class?
- [ ] Can I predict what changes when I swap two layers?
- [ ] Can I write a function decorator that takes an argument?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in function decorators
2. Refactor a class with feature flags
3. Build a coffee shop
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

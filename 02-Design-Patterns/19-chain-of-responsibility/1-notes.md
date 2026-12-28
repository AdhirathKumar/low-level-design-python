# Chain of Responsibility

**Phase 2 · Week 4 — Behavioral Patterns** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

**A request passes along a line of handlers. Each one handles it, passes it on, or stops it.** The sender doesn't know which handler will deal with it.

## Start from what you know: dependencies in a route

```python
def get_token(request): ...                      # 401 if missing
def get_user(token = Depends(get_token)): ...    # 401 if invalid
def require_admin(user = Depends(get_user)): ... # 403 if not an admin
```

Each check either lets the request continue or stops it. Add a rate limit and the others don't change. Middleware works the same way.

## Step 1 — A handler with a "next"

```python
class Handler(ABC):
    def __init__(self, next_handler: "Handler | None" = None):
        self._next = next_handler

    def handle(self, amount: int) -> str:
        if self.can_approve(amount):
            return f"approved by {type(self).__name__}"
        if self._next is None:
            return "nobody can approve this"      # decide what "the end" means
        return self._next.handle(amount)

    @abstractmethod
    def can_approve(self, amount: int) -> bool: ...
```

## Step 2 — Concrete handlers know only their own rule

```python
class TeamLead(Handler):
    def can_approve(self, amount: int) -> bool:
        return amount <= 1_000

class Manager(Handler):
    def can_approve(self, amount: int) -> bool:
        return amount <= 10_000
```

## Step 3 — Build the chain

```python
chain = TeamLead(Manager(Director()))
chain.handle(500)          # approved by TeamLead
chain.handle(5_000)        # approved by Manager
```

## Step 4 — The Pythonic version: a list

```python
def first_approver(handlers, amount):
    for handler in handlers:
        if handler.can_approve(amount):
            return handler
    return None
```

A loop over a list is easier to read, reorder and debug. Use linked handlers when a handler must also run code *after* the rest of the chain, as middleware does.

## Two styles

| Style | Behaviour | Example |
|---|---|---|
| First match wins | One handler deals with it, then stop | Expense approval, support levels |
| Everyone gets a turn | Each may change, reject or pass on | Validation, middleware, log handlers |

**Check the core:** close this file and write a support chain: bot, agent, engineer.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### Middleware: work on both sides

```python
def timing(request, call_next):
    start = time.perf_counter()
    response = call_next(request)       # the rest of the chain
    response["time"] = time.perf_counter() - start
    return response
```

A handler that runs code before *and* after the next one makes an "onion". The first handler added is the outermost layer.

### Order is a rule

Cheap checks first, and security before work: authenticate, authorise, rate-limit, validate, then process. Build the chain in one place so that the order is visible.

### Common mistakes

- **Forgetting to call the next handler.** The request disappears silently.
- **Nothing at the end of the chain.** Decide: raise, or return a default.
- **Handlers that know their neighbours,** such as `if isinstance(self._next, Manager)`.

### Chain vs Decorator

Both wrap. Every decorator normally passes the call on. A chain handler may stop it.

### In interviews

- Uses: ATM note dispensing (2000s, then 500s, then 100s), approval flows, logging levels, middleware.
- Follow-up: "what if nobody handles it?" Have an answer ready.

### FastAPI connection

You already write chains with `Depends`. The difference is that FastAPI builds the chain from function signatures.

## Self-check

- [ ] Can I write a linked chain and a list-based one?
- [ ] Can I explain the two styles?
- [ ] Do I know what happens at the end of my chain?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a support desk
2. Refactor nested validation
3. Build an ATM cash dispenser
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

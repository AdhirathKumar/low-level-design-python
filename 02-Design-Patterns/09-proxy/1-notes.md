# Proxy

**Phase 2 · Week 3 — Structural Patterns** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

**A proxy stands in for another object and controls access to it.** It has the same interface, so callers don't know whether they're talking to the real thing.

## Start from what you know: lazy loading

```python
order = session.get(Order, 1)     # one query
order.items                       # a second query runs HERE, on first access
```

SQLAlchemy gives you a stand-in for `items` that loads the real rows only when you touch it. That's a **virtual proxy**.

## Step 1 — A slow object

```python
class ReportService(ABC):
    @abstractmethod
    def report(self, month: str) -> str: ...

class RealReportService(ReportService):
    def report(self, month: str) -> str:
        time.sleep(2)                    # heavy query
        return f"report for {month}"
```

## Step 2 — A caching proxy

```python
class CachingReports(ReportService):     # same interface
    def __init__(self, real: ReportService):
        self._real = real
        self._cache: dict[str, str] = {}

    def report(self, month: str) -> str:
        if month not in self._cache:
            self._cache[month] = self._real.report(month)
        return self._cache[month]
```

## Step 3 — A protection proxy

```python
class ProtectedReports(ReportService):
    def __init__(self, real: ReportService, role: str):
        self._real = real
        self._role = role

    def report(self, month: str) -> str:
        if self._role != "admin":
            raise PermissionError("admins only")
        return self._real.report(month)
```

The real service contains no caching or permission code.

## The common kinds

| Kind | Controls | Example |
|---|---|---|
| Virtual | *When* the object is created | Lazy loading |
| Caching | *How often* it's called | Cached queries |
| Protection | *Who* may call it | Role checks |
| Remote | *Where* it lives | A client class for another service |

**Check the core:** close this file and write a lazy proxy that creates an expensive object on first use.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### `__getattr__`: a proxy for any object

```python
class LazyProxy:
    def __init__(self, factory):
        self._factory = factory
        self._target = None

    def __getattr__(self, name):          # only called when normal lookup fails
        if self._target is None:
            self._target = self._factory()
        return getattr(self._target, name)
```

This forwards every method without listing them. Two catches: `len(proxy)` and other dunder calls skip `__getattr__`, and type checkers can't see the methods.

### Tools Python gives you

`functools.lru_cache` for functions and `functools.cached_property` for one computed value per object. Use these before writing a proxy. Don't put `lru_cache` on methods without thought: the cache keeps every `self` alive.

### Order matters when you stack

`Protected(Caching(real))` checks the role, then the cache. `Caching(Protected(real))` can serve a cached admin report to a guest.

### Common mistakes

- **Never clearing a cache** after the data changes. Decide how entries expire.
- **Caching failures** by accident.
- **Hiding the cost.** Lazy loading in a loop gives you the N+1 query problem.

### In interviews

- Use it for "add caching or access control without changing the service".
- Compare: a Decorator adds features; a Proxy controls access.

### FastAPI connection

A protected dependency such as `Depends(require_admin)` does the job of a protection proxy. Generated API clients are remote proxies.

## Self-check

- [ ] Can I name four kinds of proxy with an example each?
- [ ] Can I explain why the stacking order of cache and permission matters?
- [ ] Can I explain Proxy vs Decorator?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a document proxy
2. Refactor caching and limits out of a client
3. Build a lazy image gallery
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

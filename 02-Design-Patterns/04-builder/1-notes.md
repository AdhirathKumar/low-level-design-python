# Builder

**Phase 2 · Week 2 — Creational Patterns** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

**Builder creates a complex object step by step, then hands you the finished, valid result.** It's useful when there are many optional parts, or when the parts arrive over time.

## Start from what you know: SQLAlchemy queries

```python
query = (
    select(User)
    .where(User.active)
    .order_by(User.name)
    .limit(10)
)
```

Each call adds one piece and returns something you can keep chaining. You decide which pieces to use, in readable order.

## Step 1 — The problem: too many arguments

```python
Request("POST", "/orders", None, {"X-Id": "1"}, None, 30, True, False)
```

What is `None`? What is `True`? In Java this is the main reason to use a builder. In Python, **keyword arguments already solve it**:

```python
Request("POST", "/orders", headers={"X-Id": "1"}, timeout=30, retry=True)
```

So when do you still need a builder? When building takes *steps*.

## Step 2 — A fluent builder

```python
class QueryBuilder:
    def __init__(self, table: str):
        self._table = table
        self._conditions: list[str] = []
        self._limit: int | None = None

    def where(self, condition: str) -> "QueryBuilder":
        self._conditions.append(condition)
        return self                          # this is what makes chaining work

    def limit(self, n: int) -> "QueryBuilder":
        self._limit = n
        return self

    def build(self) -> str:
        sql = f"SELECT * FROM {self._table}"
        if self._conditions:
            sql += " WHERE " + " AND ".join(self._conditions)
        if self._limit is not None:
            sql += f" LIMIT {self._limit}"
        return sql
```

Now you can add pieces conditionally:

```python
query = QueryBuilder("users").where("active = 1")
if country:
    query.where("country = :country")
sql = query.build()
```

## Step 3 — `build()` checks the rules and returns an immutable product

```python
def build(self) -> Pizza:
    if self._size is None:
        raise ValueError("size is required")
    return Pizza(self._size, tuple(self._toppings))    # frozen; tuple is a copy
```

The builder can be half-finished; the product never is.

## When to use it

| Situation | Use |
|---|---|
| Many optional fields, all known at once | Keyword arguments or a `@dataclass` |
| Parts added in a loop, conditionally, or in several places | Builder |
| Rules that involve several fields together | Builder, or checks in `__post_init__` |
| Small change to an existing frozen object | `dataclasses.replace()` |

**Check the core:** close this file and write a chainable builder whose `build()` validates and returns a frozen dataclass.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### The director

The textbook version has a **director**: a class or function that knows a recipe.

```python
def margherita(builder: PizzaBuilder) -> Pizza:
    return builder.size("medium").topping("basil").build()
```

In Python a plain function is enough.

### Reusing a builder

If `build()` returns the builder's own list, later calls change products that were already built. Copy with `tuple(...)` or `dict(...)`.

### `typing.Self`

From Python 3.11, annotate chained methods with `-> Self`. It gives the right type in subclasses too.

### Common mistakes

- **Forgetting `return self`.** The next call in the chain fails on `None`.
- **Validating in every step** when the rule needs two fields. Check it in `build()`.
- **A builder for three fields.** Keyword arguments are clearer.

### In interviews

- Typical uses: a meal or pizza order, an HTTP request, a query, a game character.
- Say why keyword arguments aren't enough in this case. That shows judgement.

### FastAPI connection

You use builders more than you write them: SQLAlchemy's `select()` is one. A search endpoint with several optional filters is a natural place for one.

## Self-check

- [ ] Can I explain why Python needs builders less often than Java?
- [ ] Can I write a fluent builder with validation in `build()`?
- [ ] Can I explain what goes wrong if the product shares the builder's list?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in an email builder
2. Refactor a function with too many arguments
3. Build a workout plan builder
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

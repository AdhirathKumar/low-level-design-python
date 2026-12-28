# Interpreter

**Phase 2 · Week 4 — Behavioral Patterns** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

**Interpreter represents a small language as a tree of objects, where each object knows how to evaluate itself.** Use it for search filters, pricing rules and simple formulas.

You'll rarely be asked for it by name, but "design a rule engine" is close.

## Start from what you know: SQLAlchemy filters

```python
condition = (User.age >= 18) & (User.country == "IN")
```

That line doesn't compare anything. It builds a tree of objects: AND, with two comparisons below it. Later, something walks the tree and produces SQL.

## Step 1 — Each rule of the language is a class

```python
class Expression(ABC):
    @abstractmethod
    def evaluate(self, context: dict[str, int]) -> int: ...

class Number(Expression):                       # the simplest parts
    def __init__(self, value: int):
        self._value = value

    def evaluate(self, context: dict[str, int]) -> int:
        return self._value

class Variable(Expression):
    def __init__(self, name: str):
        self._name = name

    def evaluate(self, context: dict[str, int]) -> int:
        return context[self._name]
```

## Step 2 — Combining expressions

```python
class Add(Expression):
    def __init__(self, left: Expression, right: Expression):
        self._left, self._right = left, right

    def evaluate(self, context: dict[str, int]) -> int:
        return self._left.evaluate(context) + self._right.evaluate(context)

# price + 5
Add(Variable("price"), Number(5)).evaluate({"price": 100})      # 105
```

This is the **Composite** pattern with an `evaluate()` method. The *context* holds the values that change from one evaluation to the next.

## Step 3 — From text to tree

The pattern covers only the tree. Turning `"price + 5"` into one is **parsing**, in two steps:

1. **Tokenise:** `"price + 5"` becomes `["price", "+", "5"]`.
2. **Parse:** build the objects from the tokens.

The example file has a small parser with `*` before `+`.

## When to use it

| Good fit | Better option |
|---|---|
| A small, stable set of rules that users can combine | |
| A full programming language | A parser library |
| Python-like expressions from trusted code | The `ast` module |
| Rules that only developers change | Plain functions |

**Never use `eval()` on user input.** It can run any code on your server.

**Check the core:** close this file and write `And`, `Or` and `Equals` expressions that filter a list of dicts.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### Operator overloading makes it pleasant

```python
class Expression(ABC):
    def __and__(self, other): return And(self, other)
    def __or__(self, other): return Or(self, other)

rule = Equals("country", "IN") & AtLeast("age", 18)
```

That's how SQLAlchemy does it. Note `&`, not `and`: Python doesn't allow overloading `and`. `&` also binds more tightly than comparisons, which is why the brackets matter.

### Precedence

Parse the lowest-priority operator at the top level. `expression` handles `+` and calls `term`, which handles `*` and calls `factor`. Each level is one small function: a **recursive descent parser**.

### Trees can do more than evaluate

The same tree can be printed, optimised or turned into SQL. When operations pile up, move them into a Visitor.

### Common mistakes

- **Putting the values into the tree** instead of the context, so it can't be reused.
- **Silently accepting leftover tokens:** `"1 + 2 3"` should be an error.
- **No limit on size or depth** for rules that come from users.

### In interviews

- Uses: rule engines, discount conditions, search queries, calculators.
- Start with the tree, and mention that parsing is a separate job.

### FastAPI connection

An API that stores discount rules as JSON, such as `{"and": [...]}`, is an interpreter whose text format is JSON. That's often better than inventing a syntax, because parsing comes for free.

## Self-check

- [ ] Can I explain how this builds on Composite?
- [ ] Can I say what the context is for?
- [ ] Can I explain why `eval()` is dangerous?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a filter language
2. Refactor hard-coded discount rules
3. Build a rule engine that reads JSON
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

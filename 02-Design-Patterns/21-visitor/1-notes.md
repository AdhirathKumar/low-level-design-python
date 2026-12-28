# Visitor

**Phase 2 · Week 4 — Behavioral Patterns** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

**Visitor lets you add new operations to a set of classes without editing those classes.** Each operation becomes its own class, with one method per type.

It's the least used pattern in LLD rounds. Know what it's for, and the short Python version.

## Start from what you know: linters

Ruff and pytest read your code as a tree of nodes: functions, calls, names. Python's own `ast` module works like this:

```python
class CallCounter(ast.NodeVisitor):
    count = 0
    def visit_Call(self, node):
        self.count += 1
        self.generic_visit(node)
```

The node classes are fixed. Anyone can add an operation by writing a visitor.

## Step 1 — The problem

You have `Text`, `Image` and `Table` in a document. You need HTML export, word count and a spell check. Next month, PDF export. Adding a method per operation to every class mixes four unrelated jobs in each one.

## Step 2 — The short Python version: `singledispatch`

```python
from functools import singledispatch

@singledispatch
def to_html(element) -> str:
    raise TypeError(f"can't export {type(element).__name__}")

@to_html.register
def _(element: Text) -> str:
    return f"<p>{element.content}</p>"

@to_html.register
def _(element: Image) -> str:
    return f"<img src='{element.url}'>"
```

Python picks the version by the type of the first argument. A new operation is a new function. The element classes stay clean.

## Step 3 — The textbook version

```python
class Visitor(ABC):
    @abstractmethod
    def visit_text(self, text: "Text"): ...
    @abstractmethod
    def visit_image(self, image: "Image"): ...

class Text:
    def __init__(self, content: str):
        self.content = content

    def accept(self, visitor: Visitor):
        return visitor.visit_text(self)      # "I'm a Text"

class HtmlExport(Visitor):
    def visit_text(self, text):
        return f"<p>{text.content}</p>"
    def visit_image(self, image):
        return f"<img src='{image.url}'>"
```

The call goes back and forth, `element.accept(visitor)` then `visitor.visit_text(element)`, so the code that runs depends on **both** types. That's **double dispatch**.

## The trade-off

| | New operation | New element type |
|---|---|---|
| Methods on the classes | Edit every class | One new class |
| Visitor | One new visitor | Edit every visitor |

**Use it when the types are stable and the operations keep growing.**

**Check the core:** close this file and write `area` and `describe` for two shapes with `singledispatch`.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### Visitors that remember

A visitor is an object, so it can collect results as it goes: a total, a list of errors, the current depth. A function needs extra arguments for that.

### Who walks the tree?

Either the elements do it (`Section.accept` passes the visitor to its children), or the visitor does. Pick one. If both do, children get visited twice.

### `match` as a third option

```python
def to_html(element):
    match element:
        case Text(content=c):
            return f"<p>{c}</p>"
        case Image(url=u):
            return f"<img src='{u}'>"
        case _:
            raise TypeError(f"can't export {type(element).__name__}")
```

It's short and clear for a fixed set of types. The `case _` makes sure unknown types aren't ignored.

### Common mistakes

- **Using it when new types are common.** Every visitor breaks each time.
- **Silently ignoring unknown types.** Raise instead.

### In interviews

- Uses: compilers, document export, tax rules per product type, file system reports.
- Give the trade-off table. That's what the question is usually about.

### FastAPI connection

Rarely needed. The nearest thing is a function that serialises different domain types, where `singledispatch` keeps the mapping outside the domain classes.

## Self-check

- [ ] Can I explain what gets easier, and what gets harder?
- [ ] Can I explain double dispatch?
- [ ] Can I write it with `singledispatch`?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in an expression visitor
2. Refactor operations out of the products
3. Build file system reports
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

# Template Method

**Phase 2 · Week 4 — Behavioral Patterns** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

**Template Method fixes the order of the steps in a parent class and lets subclasses fill in some of them.** The recipe stays the same; the ingredients change.

## Start from what you know: test classes

```python
class TestOrders(unittest.TestCase):
    def setUp(self): ...
    def test_total(self): ...
    def tearDown(self): ...
```

You never call `setUp` yourself. The framework runs setup, test, teardown in that order, and you fill in the parts. "Don't call us, we'll call you."

## Step 1 — The problem: copied workflows

```python
class CsvImport:
    def run(self, text):
        rows = [line.split(",") for line in text.splitlines()]
        rows = [r for r in rows if r[0]]
        return f"saved {len(rows)}"

class PipeImport:
    def run(self, text):
        rows = [line.split("|") for line in text.splitlines()]
        rows = [r for r in rows if r[0]]        # copied
        return f"saved {len(rows)}"             # copied
```

## Step 2 — Put the workflow in the parent

```python
class Importer(ABC):
    def run(self, text: str) -> str:            # the template method
        rows = self.parse(text)
        rows = [row for row in rows if self.is_valid(row)]
        self.after_import(len(rows))
        return f"saved {len(rows)}"

    @abstractmethod
    def parse(self, text: str) -> list[list[str]]: ...     # must be filled in

    def is_valid(self, row: list[str]) -> bool:            # may be changed
        return bool(row[0])

    def after_import(self, count: int) -> None:            # hook: does nothing
        pass
```

## Step 3 — Subclasses fill the gaps

```python
class CsvImporter(Importer):
    def parse(self, text: str) -> list[list[str]]:
        return [line.split(",") for line in text.splitlines()]
```

## Three kinds of step

| Kind | In the parent | The subclass |
|---|---|---|
| Fixed | The template method itself | Leaves it alone |
| Abstract | `@abstractmethod` | Must write it |
| Hook | A default, often empty | May override it |

**Check the core:** close this file and write a `Drink` with `prepare()`: boil, brew, pour, add extras.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### Template Method vs Strategy

| | Template Method | Strategy |
|---|---|---|
| Varies | Steps inside a fixed workflow | A whole algorithm |
| How | Inheritance, fixed per class | Composition, swappable at runtime |

If you find yourself combining variations (CSV *and* validated *and* encrypted), switch to composition.

### Protect the workflow

Python can't truly forbid overriding `run()`, but `@typing.final` makes a type checker complain if someone does.

### A function version

Pass the varying steps as functions: `run_import(text, parse=parse_csv)`. That's Strategy with less code.

### Common mistakes

- **Too many hooks.** If a subclass must override six methods to do anything, the parent isn't helping.
- **Relying on subclasses calling `super()`.** Use an empty hook, so they can't forget.
- **Cleanup that's skipped on errors.** Put it in the template with `try/finally`.

### In interviews

- Uses: data importers, report generation, game turns, test frameworks.
- Link it to Factory Method: a factory method is often one abstract step in a template.

### FastAPI connection

Custom security classes and base repositories with overridable steps follow this pattern. Dependencies with `yield` give you fixed setup and cleanup around a changing middle.

## Self-check

- [ ] Can I name the three kinds of step?
- [ ] Can I explain Template Method vs Strategy?
- [ ] Can I say why cleanup belongs in the template?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a report template
2. Refactor duplicated game loops
3. Build a data pipeline
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

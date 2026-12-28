# Composite

**Phase 2 · Week 3 — Structural Patterns** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

**Composite lets you treat a single thing and a group of things the same way.** It's the pattern for trees: folders in folders, menus in menus, teams in teams.

## Start from what you know: nested routers

```python
api = APIRouter()
api.include_router(users_router)       # which may include more routers
app.include_router(api)
```

The app doesn't care whether a router holds three routes or five more routers. You include it the same way.

## Step 1 — The problem: type checks everywhere

```python
def total_size(item) -> int:
    if isinstance(item, File):
        return item.size
    total = 0
    for child in item.children:
        total += total_size(child)
    return total
```

Every operation (size, search, print) repeats this `isinstance` check. A new type, such as a shortcut, means editing all of them.

## Step 2 — One interface for both

```python
class Node(ABC):
    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def size(self) -> int: ...

class File(Node):                              # leaf
    def __init__(self, name: str, size: int):
        super().__init__(name)
        self._size = size

    def size(self) -> int:
        return self._size

class Folder(Node):                            # composite: holds Nodes
    def __init__(self, name: str):
        super().__init__(name)
        self._children: list[Node] = []

    def add(self, node: Node) -> None:
        self._children.append(node)

    def size(self) -> int:
        return sum(child.size() for child in self._children)
```

`Folder.size()` asks each child for its size. The child may be a file or another folder, and the code doesn't care. The recursion comes from the structure.

```mermaid
classDiagram
    Node <|-- File
    Node <|-- Folder
    Folder o-- Node : children
```

## When to use it

| Good fit | Poor fit |
|---|---|
| Part-of trees of any depth | A flat list |
| The same question for a part and the whole: size, price, render | Leaves and groups have little in common |

**Check the core:** close this file and write a `Task` / `TaskGroup` pair with `hours()`.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### Where does `add()` go?

- **On the composite only** (as above): safe, because `file.add()` doesn't exist. Prefer this.
- **On the interface:** everything looks uniform, but leaves must raise an error, which breaks Liskov.

### Prevent cycles

If a folder ends up inside itself, `size()` recurses until it crashes. Check when adding:

```python
def add(self, node: Node) -> None:
    if node is self or (isinstance(node, Folder) and node.contains(self)):
        raise ValueError("a folder can't contain itself")
    self._children.append(node)
```

### Walking the tree

A recursive generator gives you search for free:

```python
def walk(self):
    yield self
    for child in self._children:
        yield from child.walk()            # leaves yield only themselves
```

### Very deep trees

Python's default recursion limit is about 1,000. For deeper trees, use a loop with your own stack.

### In interviews

- Uses: file system, organisation chart, UI components, menus, product bundles, nested discounts.
- Composite pairs well with Iterator (walking) and Visitor (new operations).

### FastAPI connection

Comment threads and category trees are composites. In Pydantic, a self-referencing model looks like `children: list["Category"] = []`.

## Self-check

- [ ] Can I explain leaf and composite with an example?
- [ ] Can I write a recursive operation with no `isinstance`?
- [ ] Do I know how a cycle happens, and how to prevent it?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in an organisation chart
2. Refactor type checks out of a pricing function
3. Build a permission system
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

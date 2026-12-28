"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from functools import singledispatch


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. Multiply.accept() calls visit_add, so the tree evaluates to 9.
#   2. Both the elements and the visitors walk the children, so numbers are
#      counted more than once.
#   3. Counter.total is a class attribute, so counts add up across counters.
#   4. Counter has no visit_multiply. Bug 1 hides this; an abstract Visitor
#      would catch it.
#   Here the visitors walk, and accept() only dispatches.
# ---------------------------------------------------------------------------
class ExpressionVisitor(ABC):
    @abstractmethod
    def visit_number(self, node: "Number") -> object: ...

    @abstractmethod
    def visit_add(self, node: "Add") -> object: ...

    @abstractmethod
    def visit_multiply(self, node: "Multiply") -> object: ...


class Number:
    def __init__(self, value: int) -> None:
        self.value = value

    def accept(self, visitor: ExpressionVisitor) -> object:
        return visitor.visit_number(self)


class Binary:
    def __init__(self, left: "Number | Binary", right: "Number | Binary") -> None:
        self.left = left
        self.right = right


class Add(Binary):
    def accept(self, visitor: ExpressionVisitor) -> object:
        return visitor.visit_add(self)


class Multiply(Binary):
    def accept(self, visitor: ExpressionVisitor) -> object:
        return visitor.visit_multiply(self)


class Evaluate(ExpressionVisitor):
    def visit_number(self, node: Number) -> int:
        return node.value

    def visit_add(self, node: Add) -> int:
        return node.left.accept(self) + node.right.accept(self)

    def visit_multiply(self, node: Multiply) -> int:
        return node.left.accept(self) * node.right.accept(self)


class Counter(ExpressionVisitor):
    def __init__(self) -> None:
        self.total = 0

    def visit_number(self, node: Number) -> None:
        self.total += 1

    def _visit_both(self, node: Binary) -> None:
        node.left.accept(self)
        node.right.accept(self)

    visit_add = _visit_both
    visit_multiply = _visit_both


# ---------------------------------------------------------------------------
# Exercise 2: products and operations
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Book:
    price: int
    pages: int

    def accept(self, visitor: "ProductVisitor") -> object:
        return visitor.visit_book(self)


@dataclass(frozen=True)
class Phone:
    price: int
    imei: str

    def accept(self, visitor: "ProductVisitor") -> object:
        return visitor.visit_phone(self)


class ProductVisitor(ABC):
    @abstractmethod
    def visit_book(self, book: Book) -> object: ...

    @abstractmethod
    def visit_phone(self, phone: Phone) -> object: ...


class Shipping(ProductVisitor):
    def visit_book(self, book: Book) -> int:
        return 20 + book.pages // 10

    def visit_phone(self, phone: Phone) -> int:
        return 100


class Label(ProductVisitor):
    def visit_book(self, book: Book) -> str:
        return f"BOOK {book.pages}p"

    def visit_phone(self, phone: Phone) -> str:
        return f"PHONE {phone.imei}"


@singledispatch
def tax(product: object) -> int:
    raise TypeError(f"no tax rule for {type(product).__name__}")


@tax.register
def _(product: Book) -> int:
    return 0


@tax.register
def _(product: Phone) -> int:
    return product.price * 18 // 100


class Insurance(ProductVisitor):  # added later: nothing above changed
    def visit_book(self, book: Book) -> int:
        return 0

    def visit_phone(self, phone: Phone) -> int:
        return phone.price // 50


# ---------------------------------------------------------------------------
# Exercise 3: the visitors walk the children. The printer must do something
# before AND after the children (change the depth), so it has to control the
# walk itself.
# ---------------------------------------------------------------------------
class FileVisitor(ABC):
    @abstractmethod
    def visit_file(self, file: "File") -> None: ...

    def visit_folder(self, folder: "Folder") -> None:
        for child in folder.children:
            child.accept(self)


class File:
    def __init__(self, name: str, size: int) -> None:
        self.name = name
        self.size = size

    def accept(self, visitor: FileVisitor) -> None:
        visitor.visit_file(self)


class Folder:
    def __init__(self, name: str, children: "list[File | Folder]") -> None:
        self.name = name
        self.children = children

    def accept(self, visitor: FileVisitor) -> None:
        visitor.visit_folder(self)


class TotalSize(FileVisitor):
    def __init__(self) -> None:
        self.total = 0

    def visit_file(self, file: File) -> None:
        self.total += file.size


class LargestFile(FileVisitor):
    def __init__(self) -> None:
        self.largest: File | None = None

    def visit_file(self, file: File) -> None:
        if self.largest is None or file.size > self.largest.size:
            self.largest = file


class TreePrinter(FileVisitor):
    def __init__(self) -> None:
        self.lines: list[str] = []
        self._depth = 0

    def visit_file(self, file: File) -> None:
        self.lines.append("  " * self._depth + f"{file.name} ({file.size})")

    def visit_folder(self, folder: Folder) -> None:
        self.lines.append("  " * self._depth + f"{folder.name}/")
        self._depth += 1
        super().visit_folder(folder)
        self._depth -= 1


def main() -> None:
    print("Exercise 1: 2 + 3 * 4")
    tree = Add(Number(2), Multiply(Number(3), Number(4)))
    counter = Counter()
    tree.accept(counter)
    assert tree.accept(Evaluate()) == 14 and counter.total == 3
    print(f"  = {tree.accept(Evaluate())}, {counter.total} numbers")

    print("\nExercise 2: operations outside the products")
    for product in (Book(300, 200), Phone(10_000, "356")):
        print(
            f"  {product.accept(Label())}: tax {tax(product)}, "
            f"shipping {product.accept(Shipping())}, insurance {product.accept(Insurance())}"
        )
    try:
        tax("a chair")
    except TypeError as error:
        print(f"  {error}")

    print("\nExercise 3: file reports")
    root = Folder("home", [File("a.txt", 5), Folder("photos", [File("cat.png", 90)]), Folder("empty", [])])
    total, largest, printer = TotalSize(), LargestFile(), TreePrinter()
    for visitor in (total, largest, printer):
        root.accept(visitor)
    assert total.total == 95 and largest.largest.name == "cat.png"
    print("  " + "\n  ".join(printer.lines))


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. What does it make easy and hard?
   Adding an operation is easy: one new visitor and no edits to the element
   classes. Adding an element type is hard: every visitor needs a new method.

2. What is double dispatch?
   Choosing the code to run from the types of two objects. accept() picks by
   the element's type, and the visit method it calls picks by the visitor's
   type.

3. Without accept() in Python?
   functools.singledispatch chooses a function by the argument's type, and
   match statements handle a small, fixed set of types.

4. Visitor for chess pieces?
   Usually not. The main operation, legal moves, belongs to each piece, so
   ordinary polymorphism is simpler. I'd consider it if many unrelated
   operations, such as scoring, drawing and export, piled up on the pieces.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

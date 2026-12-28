"""Visitor in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

from abc import ABC, abstractmethod
from functools import singledispatch


# The elements: stable, and free of export or counting code.
class Element(ABC):
    @abstractmethod
    def accept(self, visitor: "Visitor") -> object: ...


class Text(Element):
    def __init__(self, content: str) -> None:
        self.content = content

    def accept(self, visitor: "Visitor") -> object:
        return visitor.visit_text(self)


class Image(Element):
    def __init__(self, url: str) -> None:
        self.url = url

    def accept(self, visitor: "Visitor") -> object:
        return visitor.visit_image(self)


# Demo 1 (Step 3): one class per operation.
class Visitor(ABC):
    @abstractmethod
    def visit_text(self, text: Text) -> object: ...

    @abstractmethod
    def visit_image(self, image: Image) -> object: ...


class HtmlExport(Visitor):
    def visit_text(self, text: Text) -> str:
        return f"<p>{text.content}</p>"

    def visit_image(self, image: Image) -> str:
        return f"<img src='{image.url}'>"


class WordCount(Visitor):
    """A visitor can remember things as it goes."""

    def __init__(self) -> None:
        self.words = 0

    def visit_text(self, text: Text) -> None:
        self.words += len(text.content.split())

    def visit_image(self, image: Image) -> None:
        pass


# Demo 2 (Step 2): the shorter Python version. No accept() needed.
@singledispatch
def to_markdown(element: object) -> str:
    raise TypeError(f"can't export {type(element).__name__}")


@to_markdown.register
def _(element: Text) -> str:
    return element.content


@to_markdown.register
def _(element: Image) -> str:
    return f"![]({element.url})"


def main() -> None:
    page: list[Element] = [Text("Hello wide world"), Image("cat.png")]

    print("Demo 1: two operations, no changes to Text or Image")
    print(f"  {[element.accept(HtmlExport()) for element in page]}")
    counter = WordCount()
    for element in page:
        element.accept(counter)
    print(f"  words: {counter.words}")

    print("\nDemo 2: singledispatch")
    print(f"  {[to_markdown(element) for element in page]}")
    try:
        to_markdown(42)
    except TypeError as error:
        print(f"  unknown type: {error}")


if __name__ == "__main__":
    main()

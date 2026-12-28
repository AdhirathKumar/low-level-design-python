"""Interpreter in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

import re
from abc import ABC, abstractmethod


# Steps 1 and 2: the language as classes.
class Expression(ABC):
    @abstractmethod
    def evaluate(self, context: dict[str, int]) -> int: ...


class Number(Expression):
    def __init__(self, value: int) -> None:
        self._value = value

    def evaluate(self, context: dict[str, int]) -> int:
        return self._value


class Variable(Expression):
    def __init__(self, name: str) -> None:
        self._name = name

    def evaluate(self, context: dict[str, int]) -> int:
        if self._name not in context:
            raise NameError(f"unknown name: {self._name}")
        return context[self._name]


class Add(Expression):
    def __init__(self, left: Expression, right: Expression) -> None:
        self._left, self._right = left, right

    def evaluate(self, context: dict[str, int]) -> int:
        return self._left.evaluate(context) + self._right.evaluate(context)


class Multiply(Expression):
    def __init__(self, left: Expression, right: Expression) -> None:
        self._left, self._right = left, right

    def evaluate(self, context: dict[str, int]) -> int:
        return self._left.evaluate(context) * self._right.evaluate(context)


# Step 3: text to tokens to tree. One method per level of precedence.
class Parser:
    def __init__(self, text: str) -> None:
        self._tokens = re.findall(r"\d+|\w+|\S", text)
        self._position = 0

    def parse(self) -> Expression:
        result = self._expression()
        if self._peek() is not None:
            raise SyntaxError(f"unexpected {self._peek()!r}")
        return result

    def _peek(self) -> str | None:
        return self._tokens[self._position] if self._position < len(self._tokens) else None

    def _take(self) -> str:
        token = self._peek()
        if token is None:
            raise SyntaxError("unexpected end")
        self._position += 1
        return token

    def _expression(self) -> Expression:  # term + term + ...
        left = self._term()
        while self._peek() == "+":
            self._take()
            left = Add(left, self._term())
        return left

    def _term(self) -> Expression:  # factor * factor * ...
        left = self._factor()
        while self._peek() == "*":
            self._take()
            left = Multiply(left, self._factor())
        return left

    def _factor(self) -> Expression:  # number, name or ( expression )
        token = self._take()
        if token == "(":
            inner = self._expression()
            if self._take() != ")":
                raise SyntaxError("missing )")
            return inner
        if token.isdigit():
            return Number(int(token))
        if token.isidentifier():
            return Variable(token)
        raise SyntaxError(f"unexpected {token!r}")


def main() -> None:
    print("Demo 1: a tree built by hand, evaluated with different contexts")
    total = Add(Multiply(Variable("price"), Variable("quantity")), Number(50))
    for context in ({"price": 100, "quantity": 2}, {"price": 10, "quantity": 1}):
        print(f"  {context} -> {total.evaluate(context)}")

    print("\nDemo 2: the same tree from text")
    context = {"price": 100, "quantity": 2}
    for text in ("price * quantity + 50", "price * (quantity + 50)", "price + ", "1 + 2 3"):
        try:
            print(f"  {text!r} = {Parser(text).parse().evaluate(context)}")
        except SyntaxError as error:
            print(f"  {text!r}: {error}")


if __name__ == "__main__":
    main()

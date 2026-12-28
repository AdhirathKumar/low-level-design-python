"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

import operator
from abc import ABC, abstractmethod
from collections.abc import Callable

Record = dict[str, object]


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. Equals reads the record in its constructor, so a filter works for one
#      record only. The record is the context: pass it to evaluate().
#   2. And returns the result of its first part and ignores the others.
#   3. Not negates the object, which is always truthy, instead of its result.
#      It's always False.
#   4. eval() on user text can run any code.
#
# Exercise 2 needs the same classes with operators and readable text, so both
# exercises share them.
# ---------------------------------------------------------------------------
class Condition(ABC):
    @abstractmethod
    def evaluate(self, record: Record) -> bool: ...

    def __and__(self, other: "Condition") -> "Condition":
        return And(self, other)

    def __or__(self, other: "Condition") -> "Condition":
        return Or(self, other)

    def __invert__(self) -> "Condition":
        return Not(self)


class Compare(Condition):
    OPERATORS: dict[str, Callable[[object, object], bool]] = {
        "==": operator.eq,
        ">=": operator.ge,
        "<=": operator.le,
        "in": lambda actual, options: actual in options,
    }

    def __init__(self, field: str, op: str, value: object) -> None:
        if op not in self.OPERATORS:
            raise ValueError(f"unknown operator {op!r}")
        self._field = field
        self._op = op
        self._value = value

    def evaluate(self, record: Record) -> bool:
        if self._field not in record:
            return False
        return self.OPERATORS[self._op](record[self._field], self._value)

    def __str__(self) -> str:
        return f"{self._field} {self._op} {self._value!r}"


class And(Condition):
    def __init__(self, *parts: Condition) -> None:
        self._parts = parts

    def evaluate(self, record: Record) -> bool:
        return all(part.evaluate(record) for part in self._parts)

    def __str__(self) -> str:
        return "(" + " and ".join(map(str, self._parts)) + ")"


class Or(Condition):
    def __init__(self, *parts: Condition) -> None:
        self._parts = parts

    def evaluate(self, record: Record) -> bool:
        return any(part.evaluate(record) for part in self._parts)

    def __str__(self) -> str:
        return "(" + " or ".join(map(str, self._parts)) + ")"


class Not(Condition):
    def __init__(self, part: Condition) -> None:
        self._part = part

    def evaluate(self, record: Record) -> bool:
        return not self._part.evaluate(record)

    def __str__(self) -> str:
        return f"not {self._part}"


# ---------------------------------------------------------------------------
# Exercise 2: rules as data
# ---------------------------------------------------------------------------
DISCOUNTS: list[tuple[Condition, int]] = [
    (Compare("total", ">=", 1000) & Compare("country", "==", "IN"), 10),
    (Compare("items", ">=", 5) | Compare("first_order", "==", True), 5),
]


def discount(order: Record) -> int:
    return next((percent for condition, percent in DISCOUNTS if condition.evaluate(order)), 0)


# ---------------------------------------------------------------------------
# Exercise 3: JSON rules
# ---------------------------------------------------------------------------
class InvalidRule(Exception):
    pass


MAX_DEPTH = 10


def parse(rule: object, depth: int = 1) -> Condition:
    if depth > MAX_DEPTH:
        raise InvalidRule(f"rules can be nested at most {MAX_DEPTH} levels")
    if not isinstance(rule, dict):
        raise InvalidRule(f"expected an object, got {rule!r}")
    if rule.keys() == {"field", "op", "value"}:
        if rule["op"] not in Compare.OPERATORS:
            raise InvalidRule(f"unknown operator {rule['op']!r}")
        return Compare(rule["field"], rule["op"], rule["value"])
    if rule.keys() == {"not"}:
        return Not(parse(rule["not"], depth + 1))
    for key, group in (("and", And), ("or", Or)):
        if rule.keys() == {key}:
            if not isinstance(rule[key], list) or not rule[key]:
                raise InvalidRule(f"{key!r} needs a list of rules")
            return group(*(parse(part, depth + 1) for part in rule[key]))
    raise InvalidRule(f"unknown rule with keys {sorted(rule)}")


def main() -> None:
    print("Exercise 1: one filter, many records")
    condition = And(Compare("city", "==", "Pune"), Not(Compare("age", ">=", 60)))
    people = [{"city": "Pune", "age": 30}, {"city": "Pune", "age": 70}, {"city": "Delhi", "age": 30}]
    assert [condition.evaluate(person) for person in people] == [True, False, False]
    print(f"  {condition}")

    print("\nExercise 2: discounts as data")
    base = {"total": 0, "country": "IN", "items": 1, "first_order": False}
    assert discount(base) == 0
    assert discount({**base, "total": 1000}) == 10
    assert discount({**base, "total": 5000, "country": "UK"}) == 0
    assert discount({**base, "first_order": True}) == 5
    for rule, percent in DISCOUNTS:
        print(f"  {percent}%: {rule}")

    print("\nExercise 3: JSON rules")
    rule = {"and": [
        {"field": "age", "op": ">=", "value": 18},
        {"not": {"field": "country", "op": "in", "value": ["XX", "YY"]}},
    ]}
    tree = parse(rule)
    assert tree.evaluate({"age": 20, "country": "IN"}) and not tree.evaluate({"country": "IN"})
    print(f"  {tree}")
    too_deep: object = {"field": "a", "op": "==", "value": 1}
    for _ in range(MAX_DEPTH):
        too_deep = {"not": too_deep}
    for bad in ({"xor": []}, {"field": "a", "op": "~", "value": 1}, {"and": []}, too_deep):
        try:
            parse(bad)
        except InvalidRule as error:
            print(f"  refused: {error}")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. How does Interpreter relate to Composite?
   The expression tree is a Composite: numbers and fields are leaves, and AND
   or ADD are groups. Interpreter gives the nodes an evaluate() method and
   treats the tree as a sentence in a small language.

2. What is the context?
   The values that differ per evaluation, such as the record being checked.
   Keeping it out of the tree means one rule can be built once and used for
   millions of records.

3. Why not eval()?
   It runs any Python code, so a user could read files or delete data. Tricks
   to restrict it are known to be bypassed. A small tree only does what its
   classes allow.

4. Users write their own rules?
   I'd store rules as JSON, validate them when they're saved, and turn them
   into an expression tree. JSON needs no custom parser and a form can
   produce it. I'd limit the depth and the set of operators.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

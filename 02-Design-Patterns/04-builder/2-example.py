"""Builder in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

from dataclasses import dataclass


# Demo 1 (Step 2): pieces added conditionally.
class QueryBuilder:
    def __init__(self, table: str) -> None:
        self._table = table
        self._conditions: list[str] = []
        self._limit: int | None = None

    def where(self, condition: str) -> "QueryBuilder":
        self._conditions.append(condition)
        return self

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


def search_users(country: bool, limit: int | None) -> str:
    query = QueryBuilder("users").where("active = 1")
    if country:
        query.where("country = :country")
    if limit is not None:
        query.limit(limit)
    return query.build()


# Demo 2 (Step 3): build() validates and returns a frozen product.
@dataclass(frozen=True)
class Pizza:
    size: str
    toppings: tuple[str, ...]


class PizzaBuilder:
    def __init__(self) -> None:
        self._size: str | None = None
        self._toppings: list[str] = []

    def size(self, size: str) -> "PizzaBuilder":
        self._size = size
        return self

    def topping(self, name: str) -> "PizzaBuilder":
        self._toppings.append(name)
        return self

    def build(self) -> Pizza:
        if self._size is None:
            raise ValueError("size is required")
        return Pizza(self._size, tuple(self._toppings))


# Demo 3 (Going deeper): a director is just a recipe.
def margherita(builder: PizzaBuilder) -> Pizza:
    return builder.size("medium").topping("tomato").topping("basil").build()


def main() -> None:
    print("Demo 1: only the pieces you need")
    print(f"  {search_users(country=False, limit=None)}")
    print(f"  {search_users(country=True, limit=10)}")

    print("\nDemo 2: the product is always complete")
    builder = PizzaBuilder().topping("olives")
    try:
        builder.build()
    except ValueError as error:
        print(f"  no size yet: {error}")
    first = builder.size("large").build()
    second = builder.topping("mushroom").build()
    print(f"  first:  {first}")
    print(f"  second: {second}")

    print("\nDemo 3: a recipe function")
    print(f"  {margherita(PizzaBuilder())}")


if __name__ == "__main__":
    main()

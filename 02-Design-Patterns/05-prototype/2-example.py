"""Prototype in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

import copy


# Demo 2 (Steps 3 and 4): cloning and a registry of examples.
class Enemy:
    def __init__(self, name: str, hp: int, items: list[str]) -> None:
        self.name = name
        self.hp = hp
        self.items = items

    def clone(self) -> "Enemy":
        return copy.deepcopy(self)

    def __repr__(self) -> str:
        return f"Enemy({self.name!r}, hp={self.hp}, items={self.items})"


class EnemyRegistry:
    def __init__(self) -> None:
        self._prototypes: dict[str, Enemy] = {}

    def register(self, key: str, prototype: Enemy) -> None:
        self._prototypes[key] = prototype

    def spawn(self, key: str) -> Enemy:
        return self._prototypes[key].clone()


def main() -> None:
    print("Demo 1: what does each kind of copy share?")
    for label, make in (("assignment", lambda x: x), ("shallow", copy.copy), ("deep", copy.deepcopy)):
        template = {"title": "Report", "tags": ["draft"]}
        report = make(template)
        report["title"] = "Q1"
        report["tags"].append("urgent")
        print(f"  {label:<10} template is now {template}")

    print("\nDemo 2: spawn enemies from examples")
    registry = EnemyRegistry()
    registry.register("orc", Enemy("orc", 80, ["axe"]))
    registry.register("orc-chief", Enemy("orc chief", 200, ["axe", "horn"]))
    first = registry.spawn("orc")
    first.hp -= 50
    first.items.append("stolen gold")
    print(f"  first:  {first}")
    print(f"  second: {registry.spawn('orc')}  <- unaffected")
    print(f"  chief:  {registry.spawn('orc-chief')}")


if __name__ == "__main__":
    main()

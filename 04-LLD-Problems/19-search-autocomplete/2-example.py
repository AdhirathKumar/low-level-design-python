"""Search Autocomplete in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

import random
import threading
from collections import Counter


def normalise(text: str) -> str:
    return " ".join(text.lower().split())


class Node:
    __slots__ = ("children", "top")

    def __init__(self) -> None:
        self.children: dict[str, Node] = {}
        self.top: list[str] = []


class SuggestionIndex:
    """A trie that stores the best k terms at every node."""

    def __init__(self, k: int) -> None:
        self._k = k
        self._root = Node()
        self._counts: Counter[str] = Counter()

    def _rank(self, term: str) -> tuple[int, str]:
        return -self._counts[term], term  # most popular first, then A to Z

    def add(self, term: str, count: int = 1) -> None:
        if count <= 0:
            raise ValueError("counts can only grow")
        self._counts[term] += count
        node = self._root
        self._update(node, term)
        for char in term:
            node = node.children.setdefault(char, Node())
            self._update(node, term)

    def _update(self, node: Node, term: str) -> None:
        candidates = node.top if term in node.top else [*node.top, term]
        node.top = sorted(candidates, key=self._rank)[:self._k]  # a new list: readers are safe

    def top(self, prefix: str) -> list[str]:
        node = self._root
        for char in prefix:
            if char not in node.children:
                return []
            node = node.children[char]
        return list(node.top)

    def count(self, term: str) -> int:
        return self._counts[term]


class AutocompleteService:
    def __init__(self, k: int = 5, minimum: int = 1, blocked: set[str] | None = None) -> None:
        self._index = SuggestionIndex(k)
        self._minimum = minimum                # searches needed before we show a term
        self._waiting: Counter[str] = Counter()
        self._blocked = {normalise(term) for term in blocked or ()}
        self._lock = threading.Lock()

    def record(self, search: str) -> None:
        """Called after somebody has finished a search."""
        term = normalise(search)
        if not term or term in self._blocked:
            return
        with self._lock:
            if self._index.count(term):
                self._index.add(term)
                return
            self._waiting[term] += 1
            if self._waiting[term] >= self._minimum:
                self._index.add(term, self._waiting.pop(term))

    def suggest(self, prefix: str) -> list[str]:
        # Keep a space at the end: "new " shouldn't suggest "news".
        prefix = normalise(prefix) + (" " if prefix.strip() and prefix.endswith(" ") else "")
        return self._index.top(prefix)


def main() -> None:
    service = AutocompleteService(k=3, blocked={"secret plan"})
    for term, times in (("apple", 5), ("Apple pie", 3), ("app store", 9), ("apricot", 1), ("banana", 4)):
        for _ in range(times):
            service.record(term)

    print("Demo 1: the best three for each prefix")
    for prefix in ("a", "APP", "app ", "apr", "x"):
        print(f"  {prefix!r}: {service.suggest(prefix)}")

    print("\nDemo 2: popularity changes the order; blocked terms never appear")
    for _ in range(10):
        service.record("apricot")
        service.record("Secret  PLAN")
    print(f"  'a': {service.suggest('a')}, 'sec': {service.suggest('sec')}")

    print("\nDemo 3: rare searches stay private")
    careful = AutocompleteService(minimum=3)
    careful.record("my address")
    print(f"  after 1 search: {careful.suggest('my')}")
    careful.record("my address")
    careful.record("my address")
    print(f"  after 3: {careful.suggest('my')}")

    print("\nDemo 4: the same answers as sorting everything")
    rng, index, counts = random.Random(5), SuggestionIndex(k=5), Counter()
    for _ in range(5000):
        term = "".join(rng.choices("abc", k=rng.randint(1, 5)))
        counts[term] += 1
        index.add(term)
    for prefix in ("", "a", "ab", "cab", "bbbb"):
        matches = (term for term in counts if term.startswith(prefix))
        assert index.top(prefix) == sorted(matches, key=lambda t: (-counts[t], t))[:5]
    print(f"  checked with {len(counts)} different terms")


if __name__ == "__main__":
    main()

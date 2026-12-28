"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

import bisect
import functools
import heapq
import math
import random
from collections import defaultdict
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. Every record() appends the term again, so "apple" fills the whole list
#      by itself, with old counts.
#   2. sort() is ascending, so the least popular terms are kept.
#   3. suggest() doesn't convert the prefix to lower case.
#   4. An unknown prefix raises a KeyError.
#   5. "Apple" and "apple" are counted separately.
#   6. The root's top list is never filled, so an empty prefix gives nothing.
# ---------------------------------------------------------------------------
class Autocomplete:
    K = 3

    def __init__(self) -> None:
        self._root: dict = {"next": {}, "top": []}
        self._counts: defaultdict[str, int] = defaultdict(int)

    def record(self, text: str) -> None:
        term = text.lower()
        self._counts[term] += 1
        node = self._root
        self._update(node, term)
        for char in term:
            node = node["next"].setdefault(char, {"next": {}, "top": []})
            self._update(node, term)

    def _update(self, node: dict, term: str) -> None:
        terms = {*node["top"], term}
        node["top"] = sorted(terms, key=lambda t: (-self._counts[t], t))[:self.K]

    def suggest(self, prefix: str) -> list[str]:
        node = self._root
        for char in prefix.lower():
            if char not in node["next"]:
                return []
            node = node["next"][char]
        return list(node["top"])


# ---------------------------------------------------------------------------
# Exercise 2: a sorted list of words
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Product:
    name: str
    sales: int
    active: bool = True


class ProductIndex:
    def __init__(self, products: list[Product]) -> None:
        # Best first, so a smaller position means a better product.
        self._ranked = sorted((p for p in products if p.active), key=lambda p: (-p.sales, p.name))
        self._words = sorted(
            (word, position) for position, product in enumerate(self._ranked)
            for word in product.name.lower().split()
        )
        self._cached = functools.lru_cache(maxsize=1000)(self._search)  # one per index

    def suggest(self, text: str, limit: int) -> list[str]:
        return list(self._cached(text.lower(), limit))

    def _search(self, prefix: str, limit: int) -> tuple[str, ...]:
        start = bisect.bisect_left(self._words, (prefix, -1))
        positions = set()  # a product can match with two words
        for word, position in self._words[start:]:
            if not word.startswith(prefix):
                break
            positions.add(position)
        return tuple(self._ranked[p].name for p in heapq.nsmallest(limit, positions))


class SuggestionService:
    def __init__(self, products: list[Product]) -> None:
        self._index = ProductIndex(products)

    def reload(self, products: list[Product]) -> None:
        self._index = ProductIndex(products)  # built completely, then swapped

    def suggest(self, text: str, limit: int = 5) -> list[str]:
        return self._index.suggest(text, limit)


# ---------------------------------------------------------------------------
# Exercise 3: trending
#
# A search at time t counts 2 ** (t / half_life) forever. Dividing by
# 2 ** (now / half_life) gives its weight today. All scores are divided by the
# same number, so their order never changes with time alone.
#
# Those numbers would become too large for a float, so we store their base-2
# logarithm.
# ---------------------------------------------------------------------------
class TrendNode:
    __slots__ = ("children", "top", "is_term")

    def __init__(self) -> None:
        self.children: dict[str, TrendNode] = {}
        self.top: list[str] = []
        self.is_term = False


class Trending:
    MINIMUM = 0.1

    def __init__(self, k: int, half_life: float) -> None:
        self._k = k
        self._half_life = half_life
        self._root = TrendNode()
        self._log_scores: dict[str, float] = {}

    def record(self, term: str, now: float) -> None:
        added = now / self._half_life
        old = self._log_scores.get(term)
        if old is None:
            self._log_scores[term] = added
        else:  # log2(2**old + 2**added), without calculating the large numbers
            high, low = max(old, added), min(old, added)
            self._log_scores[term] = high + math.log2(1 + 2 ** (low - high))
        path = self._path(term, create=True)
        path[-1].is_term = True
        for node in path:
            node.top = self._best({*node.top, term})

    def _path(self, term: str, create: bool = False) -> list[TrendNode]:
        path = [self._root]
        for char in term:
            children = path[-1].children
            if create:
                children.setdefault(char, TrendNode())
            path.append(children[char])
        return path

    def _best(self, terms: set[str]) -> list[str]:
        return sorted(terms, key=lambda t: (-self._log_scores[t], t))[:self._k]

    def remove(self, term: str) -> None:
        del self._log_scores[term]
        path = self._path(term)
        path[-1].is_term = False
        # From the bottom up: rebuild each list from the lists of the children.
        for depth in range(len(term), -1, -1):
            node = path[depth]
            candidates = {t for child in node.children.values() for t in child.top}
            if node.is_term:
                candidates.add(term[:depth])
            node.top = self._best(candidates)

    def score(self, term: str, now: float) -> float:
        return 2 ** (self._log_scores[term] - now / self._half_life)

    def top(self, prefix: str, now: float) -> list[str]:
        try:
            node = self._path(prefix)[-1]
        except KeyError:
            return []
        return [term for term in node.top if self.score(term, now) >= self.MINIMUM]


def slow_top(events: list[tuple[str, float]], prefix: str, now: float, k: int, half_life: float) -> list[str]:
    scores: defaultdict[str, float] = defaultdict(float)
    for term, time in events:
        if term.startswith(prefix):
            scores[term] += 0.5 ** ((now - time) / half_life)
    best = sorted(scores, key=lambda t: (-scores[t], t))[:k]
    return [term for term in best if scores[term] >= Trending.MINIMUM]


def main() -> None:
    print("Exercise 1: distinct terms, most popular first")
    auto = Autocomplete()
    for term, times in (("Apple", 3), ("app", 5), ("apricot", 1), ("ape", 2)):
        for _ in range(times):
            auto.record(term)
    assert auto.suggest("AP") == ["app", "apple", "ape"] and auto.suggest("zzz") == []
    print(f"  {auto.suggest('AP')}")

    print("\nExercise 2: an index for fixed data")
    products = [
        Product("Red Pen", 50), Product("Pencil Pen Set", 80), Product("Penguin Toy", 80),
        Product("Old Pen", 999, active=False), Product("Blue Ink", 10),
    ]
    service = SuggestionService(products)
    assert service.suggest("PEN") == ["Pencil Pen Set", "Penguin Toy", "Red Pen"]
    print(f"  {service.suggest('pen', limit=2)}")
    service.reload([Product("New Pen", 1)])
    assert service.suggest("pen") == ["New Pen"] and service.suggest("zz") == []

    print("\nExercise 3: trending")
    trending = Trending(k=2, half_life=10)
    for _ in range(4):
        trending.record("old hit", now=0)
    trending.record("news", now=30)
    print(f"  at 0: {trending.score('old hit', 0):.2f}, at 30: {trending.score('old hit', 30):.2f}")
    assert trending.top("", now=30) == ["news", "old hit"]
    assert trending.top("", now=60) == ["news"] and trending.top("", now=99) == []
    trending.remove("news")
    assert trending.top("", now=30) == ["old hit"]

    rng, checked, events = random.Random(2), Trending(k=3, half_life=50), []
    for time in range(400):
        term = "".join(rng.choices("ab", k=rng.randint(1, 4)))
        events.append((term, time))
        checked.record(term, time)
        if time % 40 == 39:
            gone = rng.choice(sorted({t for t, _ in events}))
            events = [(t, when) for t, when in events if t != gone]
            checked.remove(gone)
    for prefix in ("", "a", "ab", "bb", "abab"):
        assert checked.top(prefix, now=420) == slow_top(events, prefix, 420, 3, 50)
    print("  the same results as calculating from 400 raw events")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. Why the top 5 at every node?
   Suggestions are requested for almost every key press, so reading must be
   cheap. With stored lists it takes only as many steps as the prefix has
   letters, instead of collecting and sorting all the matches.

2. What does recording cost?
   One update for each letter of the term, and each touches a list of at most
   six entries. It also costs memory: up to five references per node.

3. Ten thousand searches per second?
   I wouldn't update the index for each one. I'd write them to a log, count
   them in batches, build a new index every few minutes and swap it in.
   Suggestions can be a few minutes old.

4. Private or offensive terms?
   Show a term only after several different users have searched for it, so
   personal data never appears. Offensive terms are on a blocklist that's
   checked when recording, and again when it changes.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

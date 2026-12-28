# Search Autocomplete — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Search Autocomplete in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in an autocomplete

*Tests: counts, copies and normalising.*

`suggest` should return the 3 most popular terms. Find **at least 4** problems.

```python
class Autocomplete:
    def __init__(self):
        self.root = {"next": {}, "top": []}         # top: list of (count, term)
        self.counts = {}

    def record(self, term):
        self.counts[term] = self.counts.get(term, 0) + 1
        node = self.root
        for char in term.lower():
            node = node["next"].setdefault(char, {"next": {}, "top": []})
            node["top"].append((self.counts[term], term))
            node["top"].sort()
            node["top"] = node["top"][:3]

    def suggest(self, prefix):
        node = self.root
        for char in prefix:
            node = node["next"][char]
        return [term for count, term in node["top"]]
```

> Hint: record "apple" three times and nothing else. Record a, b and c several times, and see which survive. Ask for "App", and for "zzz".

---

## Exercise 2 — Refactor a slow suggestion endpoint

*Tests: choosing structures for fixed data.*

```python
def suggest(products, text, limit):
    matches = []
    for p in products:                       # {"name": .., "sales": .., "active": ..}
        if not p["active"]:
            continue
        words = p["name"].lower().split()
        if any(w.startswith(text.lower()) for w in words):
            matches.append(p)
    matches.sort(key=lambda p: (-p["sales"], p["name"]))
    return [p["name"] for p in matches[:limit]]
```

The products change once a day.

Refactor so that:
1. An immutable `ProductIndex` is built once and answers with `bisect` on a sorted list of words, without a trie.
2. The results are the same, including products that match with two words.
3. `reload(products)` replaces the index in one step, so that requests running at the same time see either the old or the new one.
4. Frequent short prefixes are cached. The cache belongs to one index, so it can't become outdated.

---

## Exercise 3 — Build trending suggestions

*Tests: scores that go down.*

1. `Trending(k, half_life)` with `record(term, now)` and `top(prefix, now)`.
2. A search counts 1 when it happens and loses half of its weight per `half_life`.
3. Don't update all the scores as time passes. Find a way to compare scores without that. *(Hint: instead of shrinking old scores, make new ones worth more.)*
4. `remove(term)` takes a term out completely, and the next best one moves up everywhere.
5. Terms with a score below 0.1 aren't shown.
6. Prove it against a simple version that calculates everything from the raw events.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. Why store the top 5 at every node?
2. What does it cost to record a search?
3. How would you handle ten thousand searches per second?
4. How do you keep private or offensive terms out?

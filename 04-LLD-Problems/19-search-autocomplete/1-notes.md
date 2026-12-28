# Search Autocomplete

**Phase 4 · Weeks 9–10 — Advanced Problems** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The problem

Design the suggestions that appear while someone types in a search box.

1. For a prefix, return the 5 most popular searches that begin with it.
2. Each finished search increases its popularity.
3. Answers must come within a few milliseconds.
4. Upper and lower case don't matter.
5. Some terms must never be suggested.

**Out of scope:** the search itself, spelling correction, ranking by user.

> **Stop here and try it first.** Design and code it yourself in `practice/`, for 60 to 90 minutes. Then read on and compare. You'll learn far more from the differences than from reading the answer.

## Questions to ask first

- How many different searches? *(A million. Too many to check for each key press.)*
- Must new searches appear at once? *(A short delay is fine.)*
- How are ties ordered? *(Alphabetically, so results don't jump around.)*

## The idea: do the work when writing

People type far more often than they finish a search: each search means several requests for suggestions. So make **reading** as cheap as possible.

| Approach | Suggest | Record a search |
|---|---|---|
| Check every term | O(all terms) ❌ | O(1) |
| Trie, then collect everything below | O(all matches): slow for "a" | O(length) |
| **Trie with the top 5 stored at each node** | **O(length of the prefix)** ✅ | O(length × 5) |

## The structure

```python
class Node:
    def __init__(self):
        self.children: dict[str, Node] = {}
        self.top: list[str] = []            # the best 5 below this node
```

Only the path from the root to a term is affected when its count changes. For each node on that path, check whether the term belongs in the top 5:

```python
def _update(self, node: Node, term: str) -> None:
    if term not in node.top:
        node.top.append(term)
    node.top.sort(key=self._rank)           # at most 6 entries
    del node.top[self._k:]
```

**Why is this correct?** Counts only grow. So a term can only enter a top list at the moment its own count changes, and at that moment we visit all its nodes.

## Finding the classes

| Class | Responsibility |
|---|---|
| `Node` / `SuggestionIndex` | The trie with its top lists |
| `Normaliser` | Case and spaces |
| `Blocklist` | Terms that must not appear |
| `AutocompleteService` | The facade: `suggest()`, `record()` |

**Check the core:** close this file and explain what happens to the trie when someone searches for "apple".

---

## Going deeper

### When counts can go down

If old searches should lose importance, or a term is removed, a node may need a term that *isn't* in its list. Then you have to collect candidates from the children's lists. Every child has its own top 5, so the best 5 of all of them are enough. Exercise 3 uses this.

### Trending instead of all-time

"World cup" from four years ago shouldn't win. Reduce scores over time (*exponential decay*), or count per day and rebuild the index every hour.

### Large systems

- **Collect first:** write searches to a log, count them in batches, build a new index in the background, and swap it in. Reads are never blocked.
- **Cache** the answers for one- and two-letter prefixes. There are few of them, and they're asked for most often.
- **Split** by the first letters across servers.
- **In the browser:** wait about 100 ms after the last key press before asking.

### Common mistakes

- Sorting all matches for each key press.
- A top list that contains outdated counts. Store the terms and look the counts up.
- Suggesting something a user typed once, such as personal data. Only show terms that several people searched for.

### Concurrency

Replacing a list in one assignment is safe for readers in CPython: they see the old or the new list. Writers still need a lock.

### As a FastAPI service

`GET /suggest?q=app`, with a `Cache-Control` header of a minute or so. `record()` runs in the background after a search.

## Self-check

- [ ] Can I explain why the work is done when writing?
- [ ] Can I explain why the top lists stay correct?
- [ ] Can I say what changes when counts can go down?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in an autocomplete
2. Refactor a slow suggestion endpoint
3. Build trending suggestions
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

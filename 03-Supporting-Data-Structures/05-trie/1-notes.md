# Trie

**Phase 3 · Week 5 — Data Structures for LLD** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

**A trie is a tree of characters. Words that start the same share the same path,** so finding everything that begins with "app" takes as many steps as the prefix has letters, however many words are stored.

It's pronounced "try". Use it for autocomplete, phone books and routing by prefix.

## Start from what you know: URL paths

```text
/users/me
/users/{id}
/users/{id}/orders
```

These share the start `/users`. If you draw them as a tree, a router can go down one part at a time instead of comparing every route from the beginning. A trie does this with letters.

## Step 1 — The structure

```text
        (root)
        /    \
       c      d
       |      |
       a      o
      / \     |
     r*  t*   g*          * = a word ends here
```

"car" and "cat" share `c → a`. The star matters: without it you couldn't tell whether "ca" is a word or only the start of one.

## Step 2 — The node

```python
class TrieNode:
    def __init__(self):
        self.children: dict[str, "TrieNode"] = {}
        self.is_word = False
```

## Step 3 — Insert and search

```python
class Trie:
    def __init__(self):
        self._root = TrieNode()

    def insert(self, word: str) -> None:
        node = self._root
        for char in word:
            node = node.children.setdefault(char, TrieNode())
        node.is_word = True

    def _find(self, prefix: str) -> TrieNode | None:
        node = self._root
        for char in prefix:
            if char not in node.children:
                return None
            node = node.children[char]
        return node

    def __contains__(self, word: str) -> bool:
        node = self._find(word)
        return node is not None and node.is_word
```

## Step 4 — Everything below a prefix

```python
def starting_with(self, prefix: str):
    node = self._find(prefix)
    if node is not None:
        yield from self._words_below(node, prefix)

def _words_below(self, node: TrieNode, word: str):
    if node.is_word:
        yield word
    for char in sorted(node.children):
        yield from self._words_below(node.children[char], word + char)
```

Go down to the prefix, then collect every word below it.

## Compared with other options

| | Exact lookup | Words with a prefix | Memory |
|---|---|---|---|
| `set` | O(length) | Check every word | Low |
| Sorted list with `bisect` | O(length × log n) | Fast | Low |
| Trie | O(length) | O(prefix length + results) | High in Python |

**Check the core:** close this file and write `insert` and `in`.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### Deleting a word

Clear `is_word`, then remove nodes from the bottom up while they have no children and aren't words. Don't remove "car" when deleting "carpet".

### Ranking suggestions

"All words starting with a" can be thousands. For autocomplete, store the best few at each node. Lookups become very fast, but inserts must update every node on the path. The Search Autocomplete problem in Phase 4 builds this.

### A shorter version

Nested dicts work too: `{"c": {"a": {"r": {"$": True}}}}`. It's quick to write; the class is easier to extend.

### Common mistakes

- **Forgetting the end marker,** so every prefix counts as a word.
- **Case and accents:** decide how to normalise text, and do it both when inserting and when searching.
- **Using a trie for exact lookups only.** A `set` is simpler and faster.

### In interviews

- Uses: autocomplete, phone book, spell check, word games, IP routing.
- Say why not a hash map: it can't answer prefix questions without checking every key.

### FastAPI connection

An in-memory trie can serve an autocomplete endpoint for a small, mostly fixed list. For large or changing data, use a database prefix index or a search engine.

## Self-check

- [ ] Can I explain why the end marker is needed?
- [ ] Can I write a prefix search?
- [ ] Can I say when a `set` or sorted list is better?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a word list
2. Refactor a slow contact search
3. Build a word dictionary with wildcards
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

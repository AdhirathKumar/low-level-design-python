# Trie — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Trie in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a word list

*Tests: end markers, and changes on read.*

Find **at least 3** problems.

```python
from collections import defaultdict

class Node:
    def __init__(self):
        self.children = defaultdict(Node)
        self.end = False

class WordList:
    def __init__(self):
        self.root = Node()

    def add(self, word):
        node = self.root
        for char in word:
            node = node.children[char]
        node.end = True

    def has(self, word):
        node = self.root
        for char in word:
            node = node.children[char]
        return node is not None

    def remove(self, word):
        node = self.root
        for char in word[:-1]:
            node = node.children[char]
        del node.children[word[-1]]
```

> Hint: check a word that was never added. Look at the number of nodes before and after. Add "car" and "carpet", then remove "car".

---

## Exercise 2 — Refactor a slow contact search

*Tests: replacing a scan with a trie.*

```python
class Contacts:
    def __init__(self):
        self.names = []

    def add(self, name):
        self.names.append(name)

    def search(self, prefix):
        return sorted(n for n in self.names if n.lower().startswith(prefix.lower()))

    def count(self, prefix):
        return len(self.search(prefix))
```

Refactor so that:
1. `search` doesn't look at names that don't match, ignores case, and returns the names as they were typed.
2. `count(prefix)` depends only on the length of the prefix, however many names match.
3. Two people with the same name both appear.

---

## Exercise 3 — Build a word dictionary with wildcards

*Tests: searching several paths.*

1. `add(word)` and `remove(word)`. Removing also deletes nodes that are no longer needed.
2. `match(pattern)`: `.` stands for any one letter, so `"c.t"` matches "cat" and "cut".
3. `longest_prefix(text)` returns the longest stored word that `text` starts with, or `""`.
4. `len(dictionary)` counts words, and `node_count()` counts nodes, so you can prove that removal cleans up.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. What does a trie do better than a hash map?
2. Why do nodes need an end-of-word marker?
3. What's the main cost of a trie, especially in Python?
4. How would you return only the five most popular completions?

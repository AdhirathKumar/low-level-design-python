# Doubly LinkedList — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Doubly LinkedList in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in the pointers

*Tests: following links in both directions.*

Find **at least 3** problems.

```python
class Node:
    def __init__(self, value):
        self.value = value
        self.prev = None
        self.next = None

class LinkedList:
    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def push_back(self, value):
        node = Node(value)
        if self.head is None:
            self.head = self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self.size += 1
        return node

    def push_front(self, value):
        node = Node(value)
        self.head.prev = node
        node.next = self.head
        self.head = node
        self.size += 1
        return node

    def remove(self, node):
        if node.prev:
            node.prev.next = node.next
        else:
            self.head = node.next
        if node.next:
            node.next.prev = node.prev
```

> Hint: push three values to the back and walk backwards from `tail`. Push to the front of an empty list. Remove the last node and check `tail` and `size`.

---

## Exercise 2 — Refactor a playlist built on a list

*Tests: seeing where a linked list helps.*

```python
class Playlist:
    def __init__(self):
        self.songs = []
        self.current = 0

    def add(self, song):
        self.songs.append(song)

    def play_next(self, song):                 # insert right after the current song
        self.songs.insert(self.current + 1, song)

    def remove(self, song):
        index = self.songs.index(song)
        self.songs.pop(index)
        if index < self.current:
            self.current -= 1

    def next(self):
        self.current = (self.current + 1) % len(self.songs)
        return self.songs[self.current]
```

Refactor so that:
1. `play_next`, `remove` and `next` are O(1). Use a dict from song to node; songs are unique.
2. `next()` wraps around at the end, and `previous()` works too.
3. Removing the current song makes the one after it current.
4. Removing the last remaining song leaves an empty playlist that still works.

---

## Exercise 3 — Build a browser history

*Tests: the structure from requirements.*

1. `History(home)` has `visit(url)`, `back(steps)`, `forward(steps)` and `current`.
2. `visit` removes everything ahead of the current page.
3. `back` and `forward` stop at the ends and return the page they land on.
4. Keep at most `limit` pages, and drop the oldest.
5. Implement it with nodes, not a `list`.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. When is a doubly linked list better than a Python list?
2. Why "doubly"? What can't a singly linked list do?
3. What are sentinel nodes?
4. Why does an LRU cache need both a dict and a linked list?

# Proxy — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Proxy in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a document proxy

*Tests: caching and access control done wrong.*

Rules: only the owner may read a document, and readers always see the latest text. Find **at least 3** problems.

```python
class DocumentStore:
    def __init__(self):
        self.docs = {"plan": {"owner": "asha", "text": "v1"}}

    def read(self, name, user):
        return self.docs[name]["text"]

    def write(self, name, user, text):
        self.docs[name]["text"] = text

class DocumentProxy:
    def __init__(self, store):
        self.store = store
        self.cache = {}

    def read(self, name, user):
        if name in self.cache:
            return self.cache[name]
        if self.store.docs[name]["owner"] != user:
            raise PermissionError("not yours")
        self.cache[name] = self.store.read(name, user)
        return self.cache[name]

    def write(self, name, user, text):
        self.store.write(name, user, text)
```

> Hint: let the owner read first, then someone else. Then let that person write, and let the owner read again.

---

## Exercise 2 — Refactor caching and limits out of a client

*Tests: separating the real work from access control.*

```python
class GeoClient:
    def __init__(self):
        self.calls = 0
        self.cache = {}

    def locate(self, address):
        if address in self.cache:
            return self.cache[address]
        if self.calls >= 3:
            raise RuntimeError("quota exceeded")
        self.calls += 1
        result = (len(address), len(address) * 2)      # pretend: a paid API call
        self.cache[address] = result
        return result
```

Refactor so that:
1. `GeoClient` only makes the call.
2. Caching and the quota are separate proxies with the same interface.
3. A cached answer doesn't use up quota.
4. The quota limit is configurable.

---

## Exercise 3 — Build a lazy image gallery

*Tests: a virtual proxy and `__getattr__`.*

1. `Image(path)` "loads" in its constructor: add the path to a class-level `Image.loaded` list. It has `width`, and `render()` which returns text.
2. `LazyImage(path)` has the same `render()` but loads only on first use, and only once.
3. `Gallery(images)` has `show(index)`. Creating a gallery of 1,000 lazy images loads nothing.
4. Write a general `LazyProxy(factory)` using `__getattr__` that works for `Image` too, including `width`.
5. Show one thing `LazyProxy` can't forward.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. What is a proxy, and what kinds are there?
2. Why does it matter whether the cache is inside or outside the permission check?
3. How is Proxy different from Decorator and Adapter?
4. What are the risks of a caching proxy?

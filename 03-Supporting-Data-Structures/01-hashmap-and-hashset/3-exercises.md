# HashMap / HashSet — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick HashMap / HashSet in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a session store

*Tests: keys, indexes and loops.*

Find **at least 4** problems.

```python
class Device:
    def __init__(self, user, name):
        self.user = user
        self.name = name

    def __eq__(self, other):
        return (self.user, self.name) == (other.user, other.name)

class SessionStore:
    def __init__(self):
        self.by_token = {}
        self.by_user = {}

    def add(self, token, user, expires):
        self.by_token[token] = (user, expires)
        self.by_user[user] = [token]

    def logout(self, token):
        del self.by_token[token]

    def remove_expired(self, now):
        for token, (user, expires) in self.by_token.items():
            if expires < now:
                del self.by_token[token]

    def is_valid(self, token):
        return token in list(self.by_token.keys())
```

> Hint: log one user in twice, then look at `by_user`. Log out and look again. Expire a session. Put a `Device` in a set.

---

## Exercise 2 — Refactor nested loops

*Tests: choosing the right index.*

```python
def order_report(orders, customers):
    lines = []
    for customer in customers:
        total = 0
        for order in orders:
            if order["customer_id"] == customer["id"]:
                total += order["amount"]
        lines.append((customer["name"], total))
    return lines

def duplicate_emails(customers):
    duplicates = []
    for a in customers:
        for b in customers:
            if a is not b and a["email"] == b["email"] and a["email"] not in duplicates:
                duplicates.append(a["email"])
    return duplicates
```

Refactor so that:
1. Both functions go through each list a fixed number of times, with no nested loops.
2. Customers without orders still appear, with 0.
3. The results, including their order, stay the same.

---

## Exercise 3 — Build a hash map

*Tests: how it works inside.*

1. `HashMap(capacity=8)` with `put(key, value)`, `get(key, default=None)` and `remove(key)`, which raises `KeyError` when missing.
2. Use chaining: a list of buckets, each a list of entries. Don't use `dict` or `set`.
3. `put` with an existing key replaces the value.
4. Double the capacity when there are more than 0.75 entries per bucket, and place all the entries again.
5. `len(m)` and `key in m` work, and a stored `None` is different from a missing key.
6. Test with a key class whose hash is always 1.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. How does a hash map find a value?
2. What is a collision, and how is it handled?
3. When is a lookup not O(1)?
4. Why can't a list be a dictionary key?

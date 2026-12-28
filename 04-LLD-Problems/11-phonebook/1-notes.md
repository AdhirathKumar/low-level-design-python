# PhoneBook

**Phase 4 · Weeks 7–8 — Intermediate Problems** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The problem

Design a phone book.

1. Add, change and delete contacts. A contact has a name and one or more numbers.
2. Search by the start of a **name**: typing "as" finds Asha and Ashok.
3. Search by **number**, for caller ID.
4. Numbers can be typed in different ways: `98000 00001`, `+91-98000-00001`.
5. Searching must be fast with 100,000 contacts.

**Out of scope:** syncing, photos, calling.

> **Stop here and try it first.** Design and code it yourself in `practice/`, for 60 to 90 minutes. Then read on and compare. You'll learn far more from the differences than from reading the answer.

## Questions to ask first

- Can two contacts have the same name? *(Yes. So the name can't be the key.)*
- Can two contacts share a number? *(No, for this version.)*
- Should "rao" find "Asha Rao"? *(Yes: any word of the name.)*

## The insight: one owner, several indexes

One list of contacts makes everything slow. Instead, keep the contacts in **one** place and add an index for each way of searching:

| Structure | Answers |
|---|---|
| `dict[id, Contact]` | The real data |
| `dict[number, id]` | "Who's calling?" |
| Trie of words → ids | "Names starting with…" |

The indexes store **ids**, not copies of contacts, so there's only one version of the truth.

## Finding the classes

| Class | Responsibility |
|---|---|
| `PhoneNumber` | Normalises and validates: a value object |
| `Contact` | Id, name, numbers |
| `NameIndex` | Prefix search |
| `PhoneBook` | The facade; keeps all indexes in step |

## The key decisions

**Normalise at the edge.** `PhoneNumber.parse("+91-98000-00001")` and `parse("98000 00001")` give equal objects. After that, no other code thinks about spaces and dashes.

**Contacts are immutable.** If callers could edit `contact.name` directly, the index would never find out. An update replaces the contact: remove the old one from every index, then add the new one.

```python
def update(self, contact_id, name, numbers):
    old = self.get(contact_id)
    new = Contact(contact_id, name, numbers)
    self._check_numbers(new)          # before any change
    self._unindex(old)
    self._index(new)
```

**`_index` and `_unindex` are mirror images.** Every index is updated in exactly these two places.

**Check the core:** close this file and explain why the indexes hold ids.

---

## Going deeper

### Follow-ups to expect

- **Typing on number keys** ("2742" finds "Asha"): index names by their digits. Exercise 3.
- **Typos:** fuzzy matching with edit distance, or an index of three-letter pieces.
- **Order results by how often you call:** keep a counter per contact and sort by it.
- **Groups and favourites:** another index from group to ids.
- **Merging duplicates:** contacts that share a number.

### Trie, sorted list or scan?

For a few thousand contacts, a plain scan takes about a millisecond. Say that in an interview, and then explain the trie. A sorted list with `bisect` also answers prefix searches and uses less memory, but inserting is O(n).

### Common mistakes

- Using the name as the key.
- Updating a contact without removing its old index entries, so that the old number still finds it.
- Comparing raw text: `"Asha" != "asha"`.

### Concurrency

Reads are far more common than writes. One lock around each public method is fine at this size.

### As a FastAPI service

`GET /contacts?prefix=as`, `GET /contacts/by-number/{number}`. The database does the same job with an index on the number and a prefix index on the name.

## Self-check

- [ ] Can I name each index and the question it answers?
- [ ] Can I explain why contacts are immutable here?
- [ ] Can I explain when a simple scan would be enough?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a phone book
2. Refactor contact import
3. Build search on number keys
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

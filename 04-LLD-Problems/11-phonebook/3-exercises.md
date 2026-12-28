# PhoneBook — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick PhoneBook in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a phone book

*Tests: keys, indexes and text.*

Find **at least 4** problems.

```python
class PhoneBook:
    def __init__(self):
        self.numbers = {}               # name -> list of numbers
        self.names = {}                 # number -> name

    def add(self, name, numbers):
        self.numbers[name] = numbers
        for n in numbers:
            self.names[n] = name

    def rename(self, old, new):
        self.numbers[new] = self.numbers.pop(old)

    def delete(self, name):
        del self.numbers[name]

    def search(self, prefix):
        return [n for n in self.numbers if n.startswith(prefix)]

    def who_is(self, number):
        return self.names.get(number)
```

> Hint: add two different people called Asha. Rename someone, and then look up the number. Delete someone, and look up again. Try `"98000 00001"` and `"9800000001"`.

---

## Exercise 2 — Refactor contact import

*Tests: value objects at the edge.*

```python
def import_contacts(lines):
    book, errors = {}, []
    for line in lines:
        name, number = line.split(",")
        number = number.replace(" ", "").replace("-", "")
        if number.startswith("+91"):
            number = number[3:]
        if len(number) != 10:
            errors.append(line)
            continue
        if name.strip().lower() in [n.lower() for n in book]:
            for n in book:
                if n.lower() == name.strip().lower():
                    book[n].append(number)
        else:
            book[name.strip()] = [number]
    return book, errors
```

Refactor so that:
1. Number rules are in a `PhoneNumber` class, and name rules in a `ContactName` class. Both are value objects.
2. Finding an existing contact is one dictionary lookup.
3. A number that appears twice for the same person is stored once.
4. A broken line, such as one without a comma, is reported with its line number and the reason, and doesn't stop the import.

---

## Exercise 3 — Build search on number keys

*Tests: an index for a new question.*

On old phones, 2 = abc, 3 = def, 4 = ghi, 5 = jkl, 6 = mno, 7 = pqrs, 8 = tuv, 9 = wxyz.

1. `KeypadIndex.add(name, calls=0)` and `search(digits)`, which returns names where **any word** starts with letters matching those digits: `"274"` finds "Asha" and "Ravi Ashok".
2. Results are sorted by number of calls (most first), then by name.
3. `call(name)` increases the count, and the order changes at once.
4. `search` costs time that depends on the digits and the matches, not on all contacts.
5. Digits 0 and 1 never match a letter. Empty input returns the most called contacts, up to `limit`.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. Which data structures do you use, and what for?
2. Why shouldn't the name be the key?
3. How do you keep several indexes consistent?
4. When would you not use a trie?

"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

from collections.abc import Iterator


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. has() ignores the end marker and always returns True: node is never
#      None, because defaultdict creates missing children.
#   2. For the same reason, has() adds nodes to the trie on every lookup.
#   3. remove("car") deletes the whole branch, so "carpet" is lost too.
#   Also: removing a word that isn't there adds nodes, then raises KeyError.
# ---------------------------------------------------------------------------
class Node:
    __slots__ = ("children", "end")

    def __init__(self) -> None:
        self.children: dict[str, Node] = {}
        self.end = False


class WordList:
    def __init__(self) -> None:
        self._root = Node()

    def add(self, word: str) -> None:
        node = self._root
        for char in word:
            node = node.children.setdefault(char, Node())
        node.end = True

    def _find(self, prefix: str) -> Node | None:
        node: Node | None = self._root
        for char in prefix:
            node = node.children.get(char)
            if node is None:
                return None
        return node

    def has(self, word: str) -> bool:
        node = self._find(word)
        return node is not None and node.end

    def remove(self, word: str) -> None:
        node = self._find(word)
        if node is None or not node.end:
            raise KeyError(word)
        node.end = False  # Exercise 3 also cleans up unused nodes


# ---------------------------------------------------------------------------
# Exercise 2: contacts with a count at every node
# ---------------------------------------------------------------------------
class ContactNode:
    def __init__(self) -> None:
        self.children: dict[str, ContactNode] = {}
        self.names: list[str] = []  # original spellings that end here
        self.count = 0              # names at or below this node


class Contacts:
    def __init__(self) -> None:
        self._root = ContactNode()

    def add(self, name: str) -> None:
        node = self._root
        node.count += 1
        for char in name.lower():
            node = node.children.setdefault(char, ContactNode())
            node.count += 1
        node.names.append(name)

    def _find(self, prefix: str) -> ContactNode | None:
        node: ContactNode | None = self._root
        for char in prefix.lower():
            node = node.children.get(char)
            if node is None:
                return None
        return node

    def search(self, prefix: str) -> list[str]:
        node = self._find(prefix)
        return sorted(self._below(node)) if node else []

    def _below(self, node: ContactNode) -> Iterator[str]:
        yield from node.names
        for child in node.children.values():
            yield from self._below(child)

    def count(self, prefix: str) -> int:
        node = self._find(prefix)
        return node.count if node else 0


# ---------------------------------------------------------------------------
# Exercise 3: wildcards, longest prefix and cleaning up
# ---------------------------------------------------------------------------
class WordDictionary:
    def __init__(self) -> None:
        self._root = Node()
        self._size = 0

    def add(self, word: str) -> None:
        if not word:
            raise ValueError("a word can't be empty")
        node = self._root
        for char in word:
            node = node.children.setdefault(char, Node())
        if not node.end:
            node.end = True
            self._size += 1

    def remove(self, word: str) -> None:
        path = [self._root]
        for char in word:
            child = path[-1].children.get(char)
            if child is None:
                raise KeyError(word)
            path.append(child)
        if not path[-1].end:
            raise KeyError(word)
        path[-1].end = False
        self._size -= 1
        # From the bottom up, drop nodes that lead nowhere.
        for parent, char, node in zip(reversed(path[:-1]), reversed(word), reversed(path[1:])):
            if node.children or node.end:
                break
            del parent.children[char]

    def match(self, pattern: str) -> list[str]:
        return sorted(self._match(self._root, pattern, ""))

    def _match(self, node: Node, pattern: str, word: str) -> Iterator[str]:
        if not pattern:
            if node.end:
                yield word
            return
        first, rest = pattern[0], pattern[1:]
        options = node.children if first == "." else [first]
        for char in options:
            if char in node.children:
                yield from self._match(node.children[char], rest, word + char)

    def longest_prefix(self, text: str) -> str:
        node, best = self._root, 0
        for position, char in enumerate(text, start=1):
            if char not in node.children:
                break
            node = node.children[char]
            if node.end:
                best = position
        return text[:best]

    def __len__(self) -> int:
        return self._size

    def node_count(self) -> int:
        stack, count = [self._root], 0
        while stack:
            count += 1
            stack.extend(stack.pop().children.values())
        return count


def main() -> None:
    print("Exercise 1: word list")
    words = WordList()
    words.add("car")
    words.add("carpet")
    assert not words.has("ca") and not words.has("zebra")
    words.remove("car")
    assert words.has("carpet") and not words.has("car")
    print("  'car' removed, 'carpet' kept")

    print("\nExercise 2: contacts")
    contacts = Contacts()
    for name in ("Asha Rao", "asha rao", "Ashok", "Ravi"):
        contacts.add(name)
    assert contacts.count("ash") == 3 and contacts.count("z") == 0
    print(f"  {contacts.search('ASH')}")

    print("\nExercise 3: word dictionary")
    dictionary = WordDictionary()
    for word in ("cat", "cut", "cart", "car"):
        dictionary.add(word)
    before = dictionary.node_count()
    assert dictionary.match("c.t") == ["cat", "cut"] and dictionary.match("....") == ["cart"]
    assert dictionary.longest_prefix("cartoon") == "cart" and dictionary.longest_prefix("dog") == ""
    dictionary.remove("cart")
    assert dictionary.match("car") == ["car"] and dictionary.node_count() == before - 1
    print(f"  {len(dictionary)} words in {dictionary.node_count()} nodes")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. What does a trie do better than a hash map?
   Prefix questions. A hash map only finds exact keys, so "starts with app"
   means checking every key. A trie walks three letters and everything below
   is an answer.

2. Why an end-of-word marker?
   Every prefix has a node. Without a marker you couldn't tell a stored word
   like "car" from "ca", which is only on the way to it.

3. What's the main cost?
   Memory. Each character can be a separate object with its own dict, which is
   heavy in Python. Shared prefixes help, but for a fixed list a sorted list
   with binary search is much smaller.

4. The five most popular completions?
   Store the top five at each node when words are added or their popularity
   changes. A lookup then walks the prefix and reads the list, without
   exploring everything below.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

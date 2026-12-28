"""Trie in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

import bisect
from collections.abc import Iterator


class TrieNode:
    __slots__ = ("children", "is_word")

    def __init__(self) -> None:
        self.children: dict[str, TrieNode] = {}
        self.is_word = False


class Trie:
    def __init__(self) -> None:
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

    def starting_with(self, prefix: str) -> Iterator[str]:
        node = self._find(prefix)
        if node is not None:
            yield from self._words_below(node, prefix)

    def _words_below(self, node: TrieNode, word: str) -> Iterator[str]:
        if node.is_word:
            yield word
        for char in sorted(node.children):
            yield from self._words_below(node.children[char], word + char)


# The alternative from the notes: a sorted list and binary search.
def prefix_search(sorted_words: list[str], prefix: str) -> list[str]:
    start = bisect.bisect_left(sorted_words, prefix)
    found = []
    for word in sorted_words[start:]:
        if not word.startswith(prefix):
            break
        found.append(word)
    return found


def main() -> None:
    words = ["car", "card", "care", "cat", "dog"]
    trie = Trie()
    for word in words:
        trie.insert(word)

    print("Demo 1: a prefix is not a word")
    print(f"  'car' in trie: {'car' in trie}, 'ca' in trie: {'ca' in trie}")

    print("\nDemo 2: everything that starts with...")
    for prefix in ("car", "d", "x"):
        print(f"  {prefix!r}: {list(trie.starting_with(prefix))}")

    print("\nDemo 3: for a fixed list, sorting is enough")
    print(f"  'car': {prefix_search(sorted(words), 'car')}")


if __name__ == "__main__":
    main()

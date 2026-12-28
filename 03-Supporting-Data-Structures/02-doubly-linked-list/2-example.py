"""Doubly LinkedList in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

from collections.abc import Iterator


class Node:
    __slots__ = ("value", "prev", "next")

    def __init__(self, value: object = None) -> None:
        self.value = value
        self.prev: Node | None = None
        self.next: Node | None = None


class DoublyLinkedList:
    def __init__(self) -> None:
        self._head = Node()  # sentinels: every real node has two neighbours
        self._tail = Node()
        self._head.next = self._tail
        self._tail.prev = self._head
        self._size = 0

    # Everything below is built from these two.
    def _insert_after(self, node: Node, new: Node) -> None:
        new.prev, new.next = node, node.next
        node.next.prev = new
        node.next = new
        self._size += 1

    def _unlink(self, node: Node) -> None:
        node.prev.next = node.next
        node.next.prev = node.prev
        node.prev = node.next = None
        self._size -= 1

    def push_front(self, value: object) -> Node:
        node = Node(value)
        self._insert_after(self._head, node)
        return node  # the caller can hand it back for O(1) operations

    def push_back(self, value: object) -> Node:
        node = Node(value)
        self._insert_after(self._tail.prev, node)
        return node

    def remove(self, node: Node) -> None:
        self._unlink(node)

    def move_to_front(self, node: Node) -> None:
        self._unlink(node)
        self._insert_after(self._head, node)

    def pop_back(self) -> object:
        if self._size == 0:
            raise IndexError("pop from an empty list")
        node = self._tail.prev
        self._unlink(node)
        return node.value

    def __len__(self) -> int:
        return self._size

    def __iter__(self) -> Iterator[object]:
        node = self._head.next
        while node is not self._tail:
            yield node.value
            node = node.next

    def __reversed__(self) -> Iterator[object]:
        node = self._tail.prev
        while node is not self._head:
            yield node.value
            node = node.prev


def main() -> None:
    items = DoublyLinkedList()

    print("Demo 1: add at both ends, walk both ways")
    b = items.push_back("B")
    items.push_back("C")
    items.push_front("A")
    print(f"  forwards {list(items)}, backwards {list(reversed(items))}")

    print("\nDemo 2: O(1) operations on a node we hold")
    items.move_to_front(b)
    print(f"  B to the front: {list(items)}")
    items.remove(b)
    print(f"  B removed: {list(items)}")

    print("\nDemo 3: an empty list needs no special code")
    print(f"  {items.pop_back()}, {items.pop_back()}, left: {list(items)}")
    try:
        items.pop_back()
    except IndexError as error:
        print(f"  {error}")


if __name__ == "__main__":
    main()

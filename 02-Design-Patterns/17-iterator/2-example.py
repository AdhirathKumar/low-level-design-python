"""Iterator in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

from collections.abc import Iterator
from itertools import islice


# Demo 1 (Step 2): a generator method makes the class work with `for`.
class Playlist:
    def __init__(self, songs: list[str]) -> None:
        self._songs = list(songs)

    def __iter__(self) -> Iterator[str]:
        for song in self._songs:
            yield song

    def __len__(self) -> int:
        return len(self._songs)

    def by_length(self) -> Iterator[str]:
        yield from sorted(self._songs, key=len)

    def manual(self) -> "PlaylistIterator":
        return PlaylistIterator(self._songs)


# Demo 2 (Step 3): the same iterator written by hand.
class PlaylistIterator:
    def __init__(self, songs: list[str]) -> None:
        self._songs = songs
        self._index = 0

    def __iter__(self) -> "PlaylistIterator":
        return self

    def __next__(self) -> str:
        if self._index == len(self._songs):
            raise StopIteration
        song = self._songs[self._index]
        self._index += 1
        return song


# Demo 3 (Going deeper): an endless sequence, produced on demand.
def squares() -> Iterator[int]:
    n = 1
    while True:
        yield n * n
        n += 1


def main() -> None:
    playlist = Playlist(["Yellow", "Hey Jude", "Hello"])

    print("Demo 1: for, len, in and sorted all work")
    print(f"  {list(playlist)}, {len(playlist)} songs, 'Hello' in it: {'Hello' in playlist}")
    print(f"  another way to walk: {list(playlist.by_length())}")

    print("\nDemo 2: an iterator is used up, an iterable is not")
    iterator = playlist.manual()
    print(f"  first pass {len(list(iterator))} songs, second pass {len(list(iterator))}")
    print(f"  the playlist itself: {len(list(playlist))}, then {len(list(playlist))}")

    print("\nDemo 3: take 5 from an endless generator")
    print(f"  {list(islice(squares(), 5))}")


if __name__ == "__main__":
    main()

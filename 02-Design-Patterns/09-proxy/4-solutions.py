"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

from abc import ABC, abstractmethod
from collections.abc import Callable


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. The cache is checked before the owner, so anyone can read a document
#      that the owner has read.
#   2. write() has no permission check at all.
#   3. write() doesn't clear the cache, so readers keep seeing old text.
#   Also: the proxy reaches into store.docs instead of asking the store.
# ---------------------------------------------------------------------------
class DocumentStore:
    def __init__(self) -> None:
        self._docs = {"plan": {"owner": "asha", "text": "v1"}}

    def owner(self, name: str) -> str:
        return self._docs[name]["owner"]

    def read(self, name: str) -> str:
        return self._docs[name]["text"]

    def write(self, name: str, text: str) -> None:
        self._docs[name]["text"] = text


class DocumentProxy:
    def __init__(self, store: DocumentStore) -> None:
        self._store = store
        self._cache: dict[str, str] = {}

    def _check(self, name: str, user: str) -> None:
        if self._store.owner(name) != user:
            raise PermissionError("not yours")

    def read(self, name: str, user: str) -> str:
        self._check(name, user)
        if name not in self._cache:
            self._cache[name] = self._store.read(name)
        return self._cache[name]

    def write(self, name: str, user: str, text: str) -> None:
        self._check(name, user)
        self._store.write(name, text)
        self._cache.pop(name, None)


# ---------------------------------------------------------------------------
# Exercise 2: one job per class
# ---------------------------------------------------------------------------
Point = tuple[int, int]


class Geocoder(ABC):
    @abstractmethod
    def locate(self, address: str) -> Point: ...


class GeoClient(Geocoder):
    def locate(self, address: str) -> Point:
        return (len(address), len(address) * 2)


class QuotaProxy(Geocoder):
    def __init__(self, real: Geocoder, limit: int) -> None:
        self._real = real
        self._remaining = limit

    def locate(self, address: str) -> Point:
        if self._remaining == 0:
            raise RuntimeError("quota exceeded")
        self._remaining -= 1
        return self._real.locate(address)


class CachingProxy(Geocoder):
    def __init__(self, real: Geocoder) -> None:
        self._real = real
        self._cache: dict[str, Point] = {}

    def locate(self, address: str) -> Point:
        if address not in self._cache:
            self._cache[address] = self._real.locate(address)
        return self._cache[address]


# ---------------------------------------------------------------------------
# Exercise 3: lazy images
# ---------------------------------------------------------------------------
class Image:
    loaded: list[str] = []

    def __init__(self, path: str) -> None:
        Image.loaded.append(path)
        self.path = path
        self.width = 800

    def render(self) -> str:
        return f"<{self.path}>"

    def __len__(self) -> int:
        return self.width


class LazyImage:
    def __init__(self, path: str) -> None:
        self._path = path
        self._image: Image | None = None

    def render(self) -> str:
        if self._image is None:
            self._image = Image(self._path)
        return self._image.render()


class Gallery:
    def __init__(self, images: list[LazyImage]) -> None:
        self._images = list(images)

    def show(self, index: int) -> str:
        return self._images[index].render()


class LazyProxy:
    def __init__(self, factory: Callable[[], object]) -> None:
        self._factory = factory
        self._target: object | None = None

    def __getattr__(self, name: str) -> object:
        if self._target is None:
            self._target = self._factory()
        return getattr(self._target, name)


def main() -> None:
    print("Exercise 1: checked every time, never stale")
    docs = DocumentProxy(DocumentStore())
    docs.read("plan", "asha")
    for action in (lambda: docs.read("plan", "ravi"), lambda: docs.write("plan", "ravi", "x")):
        try:
            action()
        except PermissionError as error:
            print(f"  ravi: blocked ({error})")
    docs.write("plan", "asha", "v2")
    assert docs.read("plan", "asha") == "v2"

    print("\nExercise 2: the cache sits outside the quota")
    geo = CachingProxy(QuotaProxy(GeoClient(), limit=1))
    assert geo.locate("Pune") == geo.locate("Pune") == (4, 8)
    try:
        geo.locate("Mumbai")
    except RuntimeError as error:
        print(f"  second address: {error}")

    print("\nExercise 3: images load on demand")
    gallery = Gallery([LazyImage(f"{i}.png") for i in range(1000)])
    assert Image.loaded == []
    gallery.show(7)
    print(f"  {gallery.show(7)}, loaded {Image.loaded}")
    lazy = LazyProxy(lambda: Image("proxy.png"))
    print(f"  LazyProxy: width={lazy.width}, {lazy.render()}")
    try:
        len(lazy)  # Python looks up __len__ on the type, skipping __getattr__
    except TypeError as error:
        print(f"  len(lazy): {error}")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. What is a proxy, and what kinds are there?
   An object with the same interface as the real one that controls access to
   it. Virtual proxies create it lazily, caching proxies avoid repeated work,
   protection proxies check permissions, and remote proxies hide a network
   call.

2. Cache inside or outside the permission check?
   The permission check must come first, on every call. If the cache is on the
   outside, one permitted call fills it, and everyone else gets the result
   without a check.

3. Proxy vs Decorator vs Adapter?
   Proxy: same interface, controls access. Decorator: same interface, adds
   behaviour. Adapter: different interface, so that something fits.

4. Risks of a caching proxy?
   Stale data when the source changes, unlimited memory if entries never
   expire, and serving one user's data to another if the key leaves out the
   user.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

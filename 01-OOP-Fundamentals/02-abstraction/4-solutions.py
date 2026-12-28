"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

from abc import ABC, abstractmethod
from collections.abc import Callable


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. Storage doesn't inherit from ABC, so @abstractmethod does nothing:
#      Storage() can be created.
#   2. DiskStorage never implements save(); it has write() instead. The
#      inherited save() does nothing, so reports vanish without an error.
#   3. S3Storage.save() needs an extra argument, so it can't stand in for
#      Storage.
#   4. ReportService checks isinstance() and knows about AWS regions: S3's
#      details have leaked into the caller.
#   Fix: a real ABC, one signature, and the region set in S3's constructor.
# ---------------------------------------------------------------------------
class Storage(ABC):
    @abstractmethod
    def save(self, name: str, data: str) -> None: ...


class S3Storage(Storage):
    def __init__(self, region: str) -> None:
        self._region = region
        self.bucket: dict[tuple[str, str], str] = {}

    def save(self, name: str, data: str) -> None:
        self.bucket[(self._region, name)] = data


class DiskStorage(Storage):
    def __init__(self) -> None:
        self.files: dict[str, str] = {}

    def save(self, name: str, data: str) -> None:
        self.files[name] = data


class ReportService:
    def __init__(self, storage: Storage) -> None:
        self._storage = storage

    def publish(self, name: str, data: str) -> None:
        self._storage.save(name, data)


# ---------------------------------------------------------------------------
# Exercise 2: one class per channel, looked up by name
# ---------------------------------------------------------------------------
class Channel(ABC):
    @abstractmethod
    def send(self, user: dict[str, str], message: str) -> str: ...


class EmailChannel(Channel):
    def send(self, user: dict[str, str], message: str) -> str:
        return f"SMTP to {user['email']}: {message}"


class SmsChannel(Channel):
    MAX_LENGTH = 20

    def send(self, user: dict[str, str], message: str) -> str:
        return f"SMS to {user['phone']}: {message[:self.MAX_LENGTH]}"


CHANNELS: dict[str, Channel] = {"email": EmailChannel(), "sms": SmsChannel()}


def notify(channel: str, user: dict[str, str], message: str) -> str:
    if channel not in CHANNELS:
        raise ValueError(f"unknown channel {channel}")
    return CHANNELS[channel].send(user, message)


# A new channel: one class and one registration, nothing else edited.
class WhatsAppChannel(Channel):
    def send(self, user: dict[str, str], message: str) -> str:
        return f"WhatsApp to {user['phone']}: {message}"


CHANNELS["whatsapp"] = WhatsAppChannel()


# ---------------------------------------------------------------------------
# Exercise 3: swappable cache backends
# ---------------------------------------------------------------------------
class CacheBackend(ABC):
    @abstractmethod
    def get(self, key: str) -> object | None: ...

    @abstractmethod
    def set(self, key: str, value: object) -> None: ...

    @abstractmethod
    def delete(self, key: str) -> None: ...


class MemoryBackend(CacheBackend):
    def __init__(self) -> None:
        self._data: dict[str, object] = {}

    def get(self, key: str) -> object | None:
        return self._data.get(key)

    def set(self, key: str, value: object) -> None:
        self._data[key] = value

    def delete(self, key: str) -> None:
        self._data.pop(key, None)


class LoggingBackend(CacheBackend):
    def __init__(self, inner: CacheBackend) -> None:
        self._inner = inner
        self.calls: list[str] = []

    def get(self, key: str) -> object | None:
        self.calls.append(f"get {key}")
        return self._inner.get(key)

    def set(self, key: str, value: object) -> None:
        self.calls.append(f"set {key}")
        self._inner.set(key, value)

    def delete(self, key: str) -> None:
        self.calls.append(f"delete {key}")
        self._inner.delete(key)


class UserService:
    def __init__(self, backend: CacheBackend, load_user: Callable[[str], object]) -> None:
        self._backend = backend
        self._load_user = load_user

    def get_user(self, user_id: str) -> object:
        user = self._backend.get(user_id)
        if user is None:
            user = self._load_user(user_id)
            self._backend.set(user_id, user)
        return user


def main() -> None:
    print("Exercise 1: both storages work through one interface")
    s3, disk = S3Storage("ap-south-1"), DiskStorage()
    for storage in (s3, disk):
        ReportService(storage).publish("q1", "data")
    assert s3.bucket and disk.files == {"q1": "data"}
    print(f"  {s3.bucket} {disk.files}")

    print("\nExercise 2: same calls, separate channel classes")
    user = {"email": "a@example.com", "phone": "555-0100"}
    assert notify("email", user, "hi") == "SMTP to a@example.com: hi"
    print("  " + notify("sms", user, "a message longer than twenty characters"))
    print("  " + notify("whatsapp", user, "hi"))

    print("\nExercise 3: the loader runs once, with any backend")
    loads: list[str] = []

    def load_user(user_id: str) -> object:
        loads.append(user_id)
        return {"id": user_id}

    backend = LoggingBackend(MemoryBackend())
    service = UserService(backend, load_user)
    service.get_user("u1")
    service.get_user("u1")
    assert loads == ["u1"]
    print(f"  loads={loads} calls={backend.calls}")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. Abstraction vs encapsulation?
   Abstraction hides complexity: callers use charge() without knowing which
   provider runs. Encapsulation protects data: the gateway's API key is
   internal and only its own methods use it. One is about the interface
   between classes, the other about the safety of a single class.

2. When would you use Protocol instead of ABC?
   When I can't or don't want to make the classes inherit from mine, such as
   third-party clients or simple test fakes. A type checker verifies the
   shape. I use ABC when I own the implementations and want Python to refuse
   to create an incomplete one.

3. What is a leaky abstraction?
   One where callers still need to know what's behind it. For example, a
   Storage interface whose callers must catch an S3 error. The fix is to
   translate it into the interface's own error.

4. When is adding an interface a mistake?
   When there's one implementation, nothing suggests a second, and tests
   don't need a fake. It adds a file to read and hides nothing. Extracting
   the interface later is easy.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

"""Singleton in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

import threading
from functools import lru_cache


# Demo 1 (Step 2): state set in __init__ is reset by every call.
class ForgetfulConfig:
    _instance = None

    def __new__(cls) -> "ForgetfulConfig":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        self.debug = False


# Demo 2 (Step 3): thread-safe, and set up exactly once.
class Config:
    _instance = None
    _lock = threading.Lock()
    created = 0

    def __new__(cls) -> "Config":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    instance = super().__new__(cls)
                    instance.debug = False
                    cls.created += 1
                    cls._instance = instance
        return cls._instance


# Demo 3: the version you'd use in a FastAPI app.
class Settings:
    def __init__(self) -> None:
        print("  reading settings...")


@lru_cache
def get_settings() -> Settings:
    return Settings()


def main() -> None:
    print("Demo 1: the __init__ trap")
    config = ForgetfulConfig()
    config.debug = True
    ForgetfulConfig()
    print(f"  debug is now {config.debug}  <- reset by the second call")

    print("\nDemo 2: 50 threads, one instance")
    found: list[Config] = []
    threads = [threading.Thread(target=lambda: found.append(Config())) for _ in range(50)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    print(f"  distinct objects: {len(set(map(id, found)))}, created: {Config.created}")

    print("\nDemo 3: lru_cache")
    print(f"  same object: {get_settings() is get_settings()}")


if __name__ == "__main__":
    main()

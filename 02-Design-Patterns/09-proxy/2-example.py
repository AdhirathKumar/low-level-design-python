"""Proxy in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

from abc import ABC, abstractmethod
from collections.abc import Callable


class ReportService(ABC):
    @abstractmethod
    def report(self, month: str) -> str: ...


class RealReportService(ReportService):
    def __init__(self) -> None:
        print("  (opening the reports database)")

    def report(self, month: str) -> str:
        print(f"  (slow query for {month})")
        return f"report for {month}"


# Virtual proxy: creates the real object on first use.
class LazyReports(ReportService):
    def __init__(self, factory: Callable[[], ReportService]) -> None:
        self._factory = factory
        self._real: ReportService | None = None

    def report(self, month: str) -> str:
        if self._real is None:
            self._real = self._factory()
        return self._real.report(month)


# Caching proxy (Step 2).
class CachingReports(ReportService):
    def __init__(self, real: ReportService) -> None:
        self._real = real
        self._cache: dict[str, str] = {}

    def report(self, month: str) -> str:
        if month not in self._cache:
            self._cache[month] = self._real.report(month)
        return self._cache[month]


# Protection proxy (Step 3).
class ProtectedReports(ReportService):
    def __init__(self, real: ReportService, role: str) -> None:
        self._real = real
        self._role = role

    def report(self, month: str) -> str:
        if self._role != "admin":
            raise PermissionError("admins only")
        return self._real.report(month)


def main() -> None:
    print("Demo 1: nothing is opened until the first call")
    lazy = LazyReports(RealReportService)
    print("  proxy created")
    lazy.report("Jan")

    print("\nDemo 2: the second call is served from the cache")
    cached = CachingReports(lazy)
    cached.report("Feb")
    print(f"  {cached.report('Feb')}")

    print("\nDemo 3: check permission outside the cache")
    print(f"  admin: {ProtectedReports(cached, 'admin').report('Feb')}")
    try:
        ProtectedReports(cached, "guest").report("Feb")
    except PermissionError as error:
        print(f"  guest: blocked ({error})")


if __name__ == "__main__":
    main()

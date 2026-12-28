"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

import json
from abc import ABC, abstractmethod


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. TV has set_volume() and Radio has change_volume(): there's no shared
#      device interface.
#   2. Remote checks isinstance(TV), so volume_up() does nothing on a Radio.
#   3. MuteRemote creates its own TV, so it can't work with other devices.
#   Also: mute() writes device.volume directly, skipping set_volume(), and
#   there's no upper limit on the volume.
# ---------------------------------------------------------------------------
class Device:
    MAX_VOLUME = 100

    def __init__(self, volume: int) -> None:
        self.on = False
        self._volume = volume

    @property
    def volume(self) -> int:
        return self._volume

    def set_volume(self, value: int) -> None:
        self._volume = max(0, min(value, self.MAX_VOLUME))


class TV(Device):
    def __init__(self) -> None:
        super().__init__(volume=10)


class Radio(Device):
    def __init__(self) -> None:
        super().__init__(volume=5)


class Remote:
    def __init__(self, device: Device) -> None:
        self._device = device

    def toggle(self) -> None:
        self._device.on = not self._device.on

    def volume_up(self) -> None:
        self._device.set_volume(self._device.volume + 1)


class MuteRemote(Remote):
    def mute(self) -> None:
        self._device.set_volume(0)


# ---------------------------------------------------------------------------
# Exercise 2: report x format
# ---------------------------------------------------------------------------
class Format(ABC):
    @abstractmethod
    def render(self, columns: list[str], rows: list[list[object]]) -> str: ...


class Csv(Format):
    def render(self, columns: list[str], rows: list[list[object]]) -> str:
        return "\n".join(",".join(map(str, row)) for row in [columns, *rows])


class Text(Format):
    def render(self, columns: list[str], rows: list[list[object]]) -> str:
        return "\n".join(" ".join(f"{c}={v}" for c, v in zip(columns, row)) for row in rows)


class Json(Format):
    def render(self, columns: list[str], rows: list[list[object]]) -> str:
        return json.dumps([dict(zip(columns, row)) for row in rows])


class Report(ABC):
    columns: list[str]

    def __init__(self, output: Format) -> None:
        self._output = output

    @abstractmethod
    def rows(self) -> list[list[object]]: ...

    def run(self) -> str:
        return self._output.render(self.columns, self.rows())


class Sales(Report):
    columns = ["month", "total"]

    def rows(self) -> list[list[object]]:
        return [["Jan", 100]]


class Stock(Report):
    columns = ["item", "left"]

    def rows(self) -> list[list[object]]:
        return [["pen", 7]]


class Refunds(Report):
    columns = ["order", "amount"]

    def rows(self) -> list[list[object]]:
        return [[42, 250]]


# ---------------------------------------------------------------------------
# Exercise 3: shapes and renderers
# ---------------------------------------------------------------------------
Point = tuple[int, int]


class Renderer(ABC):
    def __init__(self) -> None:
        self._parts: list[str] = []

    @abstractmethod
    def line(self, x1: int, y1: int, x2: int, y2: int) -> None: ...

    def output(self) -> str:
        return "\n".join(self._parts)


class TextRenderer(Renderer):
    def line(self, x1: int, y1: int, x2: int, y2: int) -> None:
        self._parts.append(f"line {x1},{y1} -> {x2},{y2}")


class SvgRenderer(Renderer):
    def line(self, x1: int, y1: int, x2: int, y2: int) -> None:
        self._parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>')


class Polygon:
    """Shared drawing and scaling for shapes made of straight lines."""

    def __init__(self, renderer: Renderer, points: list[Point]) -> None:
        self._renderer = renderer
        self._points = points

    def draw(self) -> None:
        for start, end in zip(self._points, self._points[1:] + self._points[:1]):
            self._renderer.line(*start, *end)

    def scaled(self, factor: int) -> "Polygon":
        return Polygon(self._renderer, [(x * factor, y * factor) for x, y in self._points])


class Rectangle(Polygon):
    def __init__(self, renderer: Renderer, x: int, y: int, width: int, height: int) -> None:
        super().__init__(renderer, [(x, y), (x + width, y), (x + width, y + height), (x, y + height)])


class Triangle(Polygon):
    def __init__(self, renderer: Renderer, p1: Point, p2: Point, p3: Point) -> None:
        super().__init__(renderer, [p1, p2, p3])


def main() -> None:
    print("Exercise 1: any remote, any device")
    radio = Radio()
    remote = MuteRemote(radio)
    remote.volume_up()
    assert radio.volume == 6
    remote.mute()
    print(f"  radio muted: {radio.volume}")

    print("\nExercise 2: reports x formats")
    assert Sales(Csv()).run() == "month,total\nJan,100"
    assert Sales(Text()).run() == "month=Jan total=100"
    assert Stock(Csv()).run() == "item,left\npen,7"
    assert Stock(Text()).run() == "item=pen left=7"
    print(f"  new on both sides: {Refunds(Json()).run()}")

    print("\nExercise 3: one shape, two renderers")
    for renderer in (TextRenderer(), SvgRenderer()):
        Triangle(renderer, (0, 0), (2, 0), (0, 2)).scaled(2).draw()
        print("  " + renderer.output().replace("\n", "\n  "))
    text = TextRenderer()
    Rectangle(text, 1, 1, 2, 3).draw()
    assert text.output().count("line") == 4


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. What problem does Bridge solve?
   A class that varies in two independent ways needs one subclass per
   combination. Bridge splits it into two hierarchies joined by a reference,
   so the count is a sum instead of a product.

2. Bridge vs Strategy?
   They look alike in code. Strategy swaps one algorithm inside a class.
   Bridge separates two whole hierarchies that are both expected to grow.

3. Bridge vs Adapter?
   An adapter is a fix after the fact for interfaces that don't match. A
   bridge is designed in advance to keep two sides independent.

4. How do you spot it?
   Class names that combine two ideas, like EmailAlert and SmsAlert, and a
   new value on one side forcing several new classes.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

from dataclasses import dataclass, replace


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. subject() doesn't return self, so the chain breaks on None.
#   2. _attachments is a class attribute, shared by every builder.
#   3. build() hands over the builder's own list, so later attach() calls
#      change emails that were already built.
#   4. build() doesn't check that a recipient was set.
#   Also: Email itself can be changed after it's built.
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Email:
    to: str
    subject: str
    attachments: tuple[str, ...]


class EmailBuilder:
    def __init__(self) -> None:
        self._to: str | None = None
        self._subject = ""
        self._attachments: list[str] = []

    def to(self, address: str) -> "EmailBuilder":
        self._to = address
        return self

    def subject(self, text: str) -> "EmailBuilder":
        self._subject = text
        return self

    def attach(self, name: str) -> "EmailBuilder":
        self._attachments.append(name)
        return self

    def build(self) -> Email:
        if self._to is None:
            raise ValueError("an email needs a recipient")
        return Email(self._to, self._subject, tuple(self._attachments))


# ---------------------------------------------------------------------------
# Exercise 2: a builder earns its place because routes arrive over time.
# Without requirement 2, a frozen dataclass with defaults would be enough.
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Server:
    host: str
    port: int
    workers: int
    debug: bool
    cert: str | None
    routes: tuple[str, ...]

    def __post_init__(self) -> None:
        if self.debug and self.workers > 1:
            raise ValueError("debug needs one worker")

    @property
    def ssl(self) -> bool:
        return self.cert is not None  # derived, so it can't disagree with cert


class ServerBuilder:
    def __init__(self, host: str = "localhost", port: int = 8000) -> None:
        self._host = host
        self._port = port
        self._workers = 1
        self._debug = False
        self._cert: str | None = None
        self._routes: list[str] = []

    def workers(self, count: int) -> "ServerBuilder":
        self._workers = count
        return self

    def debug(self) -> "ServerBuilder":
        self._debug = True
        return self

    def ssl(self, cert: str) -> "ServerBuilder":
        self._cert = cert
        return self

    def route(self, path: str) -> "ServerBuilder":
        self._routes.append(path)
        return self

    def build(self) -> Server:
        return Server(self._host, self._port, self._workers, self._debug, self._cert, tuple(self._routes))


# ---------------------------------------------------------------------------
# Exercise 3: workout plan
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Exercise:
    name: str
    sets: int
    reps: int
    rest_seconds: int = 0


@dataclass(frozen=True)
class Workout:
    name: str
    warmup_minutes: int
    exercises: tuple[Exercise, ...]

    @property
    def total_sets(self) -> int:
        return sum(e.sets for e in self.exercises)


class WorkoutBuilder:
    def __init__(self, name: str) -> None:
        self._name = name
        self._warmup = 0
        self._exercises: list[Exercise] = []

    def warmup(self, minutes: int) -> "WorkoutBuilder":
        self._warmup = minutes
        return self

    def exercise(self, name: str, sets: int, reps: int) -> "WorkoutBuilder":
        self._exercises.append(Exercise(name, sets, reps))
        return self

    def rest(self, seconds: int) -> "WorkoutBuilder":
        if not self._exercises:
            raise ValueError("add an exercise before rest()")
        # Exercise is frozen, so swap in a changed copy. Workouts already built
        # keep the old one.
        self._exercises[-1] = replace(self._exercises[-1], rest_seconds=seconds)
        return self

    def build(self) -> Workout:
        if not self._exercises:
            raise ValueError("a workout needs at least one exercise")
        return Workout(self._name, self._warmup, tuple(self._exercises))


def beginner_plan() -> Workout:
    return (
        WorkoutBuilder("Beginner")
        .warmup(5)
        .exercise("squat", 3, 10).rest(60)
        .exercise("push-up", 3, 8).rest(60)
        .build()
    )


def main() -> None:
    print("Exercise 1: independent, finished emails")
    builder = EmailBuilder().to("a@example.com").subject("Hi").attach("one.pdf")
    first = builder.build()
    builder.attach("two.pdf")
    other = EmailBuilder().to("b@example.com").build()
    assert first.attachments == ("one.pdf",) and other.attachments == ()
    print(f"  {first}")

    print("\nExercise 2: server")
    server = ServerBuilder().route("/a").route("/b").ssl("site.pem").build()
    assert server.ssl and server.routes == ("/a", "/b")
    try:
        ServerBuilder().debug().workers(4).build()
    except ValueError as error:
        print(f"  debug with 4 workers: blocked ({error})")

    print("\nExercise 3: workouts")
    plan = WorkoutBuilder("Legs").exercise("squat", 3, 10)
    short = plan.build()
    longer = plan.rest(90).exercise("lunge", 2, 12).build()
    assert short.total_sets == 3 and longer.total_sets == 5
    assert short.exercises[0].rest_seconds == 0
    try:
        WorkoutBuilder("x").rest(10)
    except ValueError as error:
        print(f"  rest() first: blocked ({error})")
    print(f"  {beginner_plan().name}: {beginner_plan().total_sets} sets")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. What does Builder solve that keyword arguments don't?
   Building in steps: adding parts in a loop, under conditions, or from
   different places, and checking the whole thing at the end. If every value
   is known at once, keyword arguments are simpler.

2. Why return an immutable object?
   build() has just checked the rules. If the product could change
   afterwards, those checks would mean nothing. It also stops a reused
   builder from changing earlier products.

3. What is a director?
   Something that knows a recipe: which builder steps to call, in which
   order, for a standard product. In Python it's usually a function.

4. Builder vs Factory?
   A factory decides which class to create and returns it in one call. A
   builder creates one kind of object with many configurations, over several
   calls.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. If the hotel fails, the flight stays booked. It must be cancelled.
#   2. except Exception: return None hides what went wrong, and hides real
#      bugs too.
#   3. The subsystems are created inside, so you can't test with other data.
#   4. The price rules live in the facade. They belong in a pricing class.
# ---------------------------------------------------------------------------
class BookingError(Exception):
    pass


class Flights:
    def __init__(self) -> None:
        self.booked: list[str] = []

    def book(self, city: str) -> None:
        self.booked.append(city)

    def cancel(self, city: str) -> None:
        self.booked.remove(city)


class Hotels:
    def __init__(self, rooms: int) -> None:
        self.rooms = rooms

    def book(self, city: str) -> None:
        if self.rooms == 0:
            raise BookingError(f"no rooms in {city}")
        self.rooms -= 1


class TripPricing:
    def price(self, nights: int) -> int:
        price = nights * 2000
        return price * 90 // 100 if nights > 5 else price


class TripFacade:
    def __init__(self, flights: Flights, hotels: Hotels, pricing: TripPricing) -> None:
        self._flights = flights
        self._hotels = hotels
        self._pricing = pricing

    def book(self, city: str, nights: int) -> int:
        self._flights.book(city)
        try:
            self._hotels.book(city)
        except BookingError:
            self._flights.cancel(city)
            raise
        return self._pricing.price(nights)


# ---------------------------------------------------------------------------
# Exercise 2: video service
# ---------------------------------------------------------------------------
class UnsupportedFormat(Exception):
    pass


class VideoNotFound(Exception):
    pass


class VideoService:
    JOBS = ("transcode", "thumbnail")

    def __init__(self, files: dict, queue: list, db: dict) -> None:
        self._files = files
        self._queue = queue
        self._db = db

    def upload(self, name: str, data: bytes) -> None:
        if not name.endswith(".mp4"):
            raise UnsupportedFormat("only mp4")
        key = f"raw/{name}"
        self._files[key] = data
        self._process(name, key)

    def retry(self, name: str) -> None:
        if name not in self._db:
            raise VideoNotFound("not found")
        self._process(name, self._db[name]["key"])

    def _process(self, name: str, key: str) -> None:
        self._db[name] = {"key": key, "status": "processing"}
        self._queue.extend((job, key) for job in self.JOBS)


def upload_route(service: VideoService, name: str, data: bytes) -> tuple[int, str]:
    try:
        service.upload(name, data)
    except UnsupportedFormat as error:
        return 400, str(error)
    return 202, name


def retry_route(service: VideoService, name: str) -> tuple[int, str]:
    try:
        service.retry(name)
    except VideoNotFound as error:
        return 404, str(error)
    return 202, name


# ---------------------------------------------------------------------------
# Exercise 3: smart home
# ---------------------------------------------------------------------------
class DoorOpen(Exception):
    pass


class Lights:
    def __init__(self) -> None:
        self.brightness = 0

    def set(self, brightness: int) -> None:
        if not 0 <= brightness <= 100:
            raise ValueError("brightness must be from 0 to 100")
        self.brightness = brightness


class Thermostat:
    def __init__(self) -> None:
        self.degrees = 21

    def set(self, degrees: int) -> None:
        self.degrees = degrees


class Alarm:
    def __init__(self) -> None:
        self.armed = False
        self.door_open = False

    def arm(self) -> None:
        if self.door_open:
            raise DoorOpen("close the door first")
        self.armed = True

    def disarm(self) -> None:
        self.armed = False


class SmartHome:
    def __init__(self, lights: Lights, thermostat: Thermostat, alarm: Alarm) -> None:
        self._lights = lights
        self._thermostat = thermostat
        self._alarm = alarm

    def arrive(self) -> None:
        self._alarm.disarm()
        self._thermostat.set(21)
        self._lights.set(70)

    def leave(self) -> None:
        before = (self._lights.brightness, self._thermostat.degrees)
        self._lights.set(0)
        self._thermostat.set(16)
        try:
            self._alarm.arm()
        except DoorOpen:
            self._lights.set(before[0])
            self._thermostat.set(before[1])
            raise


def main() -> None:
    print("Exercise 1: all or nothing")
    flights = Flights()
    trips = TripFacade(flights, Hotels(rooms=1), TripPricing())
    print(f"  Goa for 6 nights: {trips.book('Goa', 6)}")
    try:
        trips.book("Goa", 2)
    except BookingError as error:
        print(f"  second trip: {error}")
    assert flights.booked == ["Goa"]

    print("\nExercise 2: thin routes")
    queue: list = []
    service = VideoService({}, queue, {})
    print(f"  {upload_route(service, 'a.mp4', b'x')} {upload_route(service, 'a.gif', b'x')}")
    print(f"  {retry_route(service, 'a.mp4')} {retry_route(service, 'b.mp4')}")
    assert len(queue) == 4

    print("\nExercise 3: smart home")
    lights, thermostat, alarm = Lights(), Thermostat(), Alarm()
    home = SmartHome(lights, thermostat, alarm)
    home.arrive()
    alarm.door_open = True
    try:
        home.leave()
    except DoorOpen as error:
        print(f"  leave(): {error}; lights={lights.brightness}, {thermostat.degrees} degrees")
    alarm.door_open = False
    home.leave()
    assert (lights.brightness, thermostat.degrees, alarm.armed) == (0, 16, True)
    print("  left: lights off, 16 degrees, armed")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. What is a facade?
   One class that offers simple methods over several subsystems and knows the
   order to call them in. ParkingLot.park() is an example: it finds a spot,
   assigns it and issues a ticket, and the caller sees one method.

2. Facade vs Adapter?
   An adapter makes one existing class fit an interface I already have. A
   facade invents a new, simpler interface over several classes.

3. How do you keep it from becoming a god class?
   It only coordinates. Calculations and rules stay in the subsystems, and I
   split it by task when it grows. I also don't add options for rare cases;
   those callers can use the subsystems directly.

4. Why not raise HTTPException?
   The same facade may be used by a background job or a script, where HTTP
   means nothing. It raises domain errors, and the route maps them to status
   codes.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

# Facade — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Facade in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a trip-booking facade

*Tests: what a facade must handle and what it must not do.*

`book()` should either book everything or leave nothing booked, and callers should learn what went wrong. Find **at least 4** problems.

```python
class Flights:
    def __init__(self): self.booked = []
    def book(self, city): self.booked.append(city)
    def cancel(self, city): self.booked.remove(city)

class Hotels:
    def __init__(self, rooms): self.rooms = rooms
    def book(self, city):
        if self.rooms == 0:
            raise RuntimeError("no rooms")
        self.rooms -= 1

class TripFacade:
    def __init__(self):
        self.flights = Flights()
        self.hotels = Hotels(rooms=1)

    def book(self, city, nights):
        try:
            self.flights.book(city)
            self.hotels.book(city)
        except Exception:
            return None
        price = nights * 2000
        if nights > 5:
            price = price * 90 // 100
        return price
```

> Hint: book two trips and then look at `flights.booked`. How would you test this with a hotel that has 10 rooms?

---

## Exercise 2 — Refactor a route that knows too much

*Tests: extracting a facade.*

```python
def upload_video(files, queue, db, name, data):
    if not name.endswith(".mp4"):
        return 400, "only mp4"
    key = f"raw/{name}"
    files[key] = data
    db[name] = {"key": key, "status": "processing"}
    queue.append(("transcode", key))
    queue.append(("thumbnail", key))
    return 202, name

def retry_video(files, queue, db, name):
    if name not in db:
        return 404, "not found"
    key = db[name]["key"]
    db[name]["status"] = "processing"
    queue.append(("transcode", key))
    queue.append(("thumbnail", key))
    return 202, name
```

Refactor so that:
1. A `VideoService` facade has `upload(name, data)` and `retry(name)`, and knows nothing about HTTP status codes.
2. Problems are raised as your own exceptions.
3. The repeated queueing code exists once.
4. The two route functions only translate results and exceptions into `(status, body)`.

---

## Exercise 3 — Build a smart-home facade

*Tests: coordination and undoing.*

1. Subsystems: `Lights` (brightness 0 to 100), `Thermostat` (temperature) and `Alarm` (armed or not). Arming fails if a door is open.
2. `SmartHome.leave()` turns the lights off, sets 16 degrees and arms the alarm.
3. `SmartHome.arrive()` disarms the alarm, sets 21 degrees and sets the lights to 70.
4. If the alarm can't be armed, `leave()` restores the lights and temperature, and raises an error.
5. Subsystems are passed in and stay usable on their own.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. What is a facade? Give an example from an LLD problem.
2. How is it different from Adapter?
3. How do you stop a facade from becoming a god class?
4. Why shouldn't a facade raise `HTTPException`?

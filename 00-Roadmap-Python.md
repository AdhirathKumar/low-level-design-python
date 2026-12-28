# LLD Roadmap 2026 — Python Edition

> A Python version of the [general roadmap](00-Roadmap.md), which stays the source of truth. Topics, order and durations are the same. Each item adds the Python features and idioms to focus on. Where a topic shows up in everyday FastAPI work, a **FastAPI** note connects it to code you already write.

Total duration: **10 weeks** (fast track: **5 weeks**) · Total topics: **58**

| Phase | Focus | Duration | Fast track | Topics |
|-------|-------|----------|------------|--------|
| 1 | OOP Fundamentals | 1 week | 0.5 week | 6 |
| 2 | Design Patterns | 3 weeks | 1.5 weeks | 23 |
| 3 | Supporting Data Structures | 1 week | 0 weeks | 6 |
| 4 | LLD Problems | 5 weeks | 3 weeks | 23 |

> The fast-track numbers were handwritten by the speaker at the end of the video. They likely mean a compressed plan, with Phase 3 skipped if you already know DSA.

## Python toolkit for LLD

These come up in almost every topic below, so get comfortable with them first:

- **Type hints**: `typing` (`Optional`, `Protocol`, `Generic`, `TypeVar`). Interviewers read them as your interface contracts.
- **`dataclasses`**: `@dataclass`, `field(default_factory=...)`, `frozen=True` for value objects.
- **`enum.Enum`**: statuses, vehicle types, directions, and so on.
- **`abc`**: `ABC` and `@abstractmethod` for interfaces.
- **Concurrency**: `threading.Lock` / `RLock`, `queue.Queue`, `concurrent.futures`. Know what the GIL does and doesn't protect you from.
- **Project layout**: one module per concern, a `main.py` driver, `pytest` for quick checks. Machine coding rounds expect runnable code.

> **FastAPI in interviews:** use FastAPI to *recognize* patterns, not to *answer* LLD rounds. Those rounds expect in-memory, plain Python (classes, a `main.py` driver, tests), not routes and a database.

## Phase 1: OOP Fundamentals (1 Week)

6 topics.

### Week 1 — Core OOPs Concepts

- [ ] [Encapsulation](01-OOP-Fundamentals/01-encapsulation/1-notes.md): `_protected` / `__private` naming conventions (name mangling), `@property` getters and setters · *FastAPI:* Pydantic `PrivateAttr` and `@computed_field`
- [ ] [Abstraction](01-OOP-Fundamentals/02-abstraction/1-notes.md): `abc.ABC` with `@abstractmethod`, or `typing.Protocol` for structural interfaces · *FastAPI:* a repository interface that routes depend on instead of the database directly
- [ ] [Inheritance](01-OOP-Fundamentals/03-inheritance/1-notes.md): `super()`, multiple inheritance and the MRO (`Class.__mro__`), mixins · *FastAPI:* Pydantic schema inheritance (`UserBase` → `UserCreate` / `UserRead`)
- [ ] [Classes & Objects](01-OOP-Fundamentals/04-classes-and-objects/1-notes.md): instance vs class attributes, `@classmethod` / `@staticmethod`, dunder methods (`__repr__`, `__eq__`, `__hash__`), `@dataclass` · *FastAPI:* when to use a Pydantic `BaseModel` (validation at the edges) vs a `@dataclass` (domain objects)
- [ ] [Constructors & Access Modifiers](01-OOP-Fundamentals/05-constructors-and-access-modifiers/1-notes.md): `__init__` vs `__new__`, alternative constructors with `@classmethod`. Python has no real access modifiers, only naming conventions.
- [ ] [SOLID Principles](01-OOP-Fundamentals/06-solid-principles/1-notes.md): apply them with ABCs/Protocols and duck typing. Dependency injection goes through `__init__` arguments. · *FastAPI:* `Depends()` is dependency injection (the D in SOLID), and thin routes that call service classes follow single responsibility (the S).

## Phase 2: Design Patterns (3 Weeks)

23 topics.

> Python's first-class functions, modules and dynamic typing make some classic GoF patterns much smaller. Learn the textbook class-based version for interviews, and also the Pythonic shortcut.

### Week 2 — Creational Patterns

- [ ] [Singleton](02-Design-Patterns/01-singleton/1-notes.md) (Logger, DB Pool, Config) ⭐⭐: a module-level instance is the Pythonic singleton. Also know the `__new__` override, the metaclass approach, and thread-safe lazy init with a `Lock`. · *FastAPI:* `@lru_cache` on `get_settings()` with pydantic-settings, and a DB engine created once at startup
- [ ] [Factory Method](02-Design-Patterns/02-factory-method/1-notes.md) (Frameworks, APIs) ⭐⭐: a registry `dict` mapping names to classes or callables, or `@classmethod` factories · *FastAPI:* a dependency function that returns a different implementation based on config
- [ ] [Abstract Factory](02-Design-Patterns/03-abstract-factory/1-notes.md) (UI Toolkits) ⭐: ABC factory interfaces with concrete factory classes
- [ ] [Builder](02-Design-Patterns/04-builder/1-notes.md) ⭐⭐: fluent methods that `return self`. Keyword arguments and `@dataclass` defaults often replace it, so be ready to say when a builder is still worth it. · *FastAPI:* SQLAlchemy's `select(...).where(...).order_by(...)` is a fluent builder
- [ ] [Prototype](02-Design-Patterns/05-prototype/1-notes.md) (Object cloning): `copy.copy` vs `copy.deepcopy`, custom `__copy__` / `__deepcopy__`

### Week 3 — Structural Patterns

- [ ] [Adapter](02-Design-Patterns/06-adapter/1-notes.md) (Payment gateway wrappers) ⭐: wrap a third-party client behind your own ABC · *FastAPI:* wrapping an external API's `httpx` client so routes never see its quirks
- [ ] [Facade](02-Design-Patterns/07-facade/1-notes.md) (AWS SDK, service layers) ⭐⭐: a single service class or module that hides subsystems (think `boto3` behind a small API) · *FastAPI:* the service layer your routes call
- [ ] [Decorator](02-Design-Patterns/08-decorator/1-notes.md) (Java I/O, middleware) ⭐⭐: the GoF object wrapper vs Python's `@decorator` syntax. Know both, and know how they differ. Use `functools.wraps`. · *FastAPI:* `@app.get(...)` uses Python's decorator syntax but registers a route rather than wrapping it. Middleware is the closer match to the GoF pattern.
- [ ] [Proxy](02-Design-Patterns/09-proxy/1-notes.md) (Caching, lazy loading) ⭐⭐: delegate with `__getattr__`, cache with `functools.lru_cache` / `cached_property`
- [ ] [Composite](02-Design-Patterns/10-composite/1-notes.md) (File systems, UI trees) ⭐: a shared ABC for leaf and container, plus recursive `__iter__` · *FastAPI:* `APIRouter`s nested with `include_router`
- [ ] [Bridge](02-Design-Patterns/11-bridge/1-notes.md) (Device + remote abstraction): pass the implementation into the abstraction through composition
- [ ] [Flyweight](02-Design-Patterns/12-flyweight/1-notes.md) (Game sprites, glyph rendering): `__slots__` to cut per-object memory, shared instances via a factory `dict`, `sys.intern`

### Week 4 — Behavioral Patterns

- [ ] [Observer](02-Design-Patterns/13-observer/1-notes.md) (Kafka consumers, pub/sub) ⭐⭐: subscriber lists of callables, `weakref` to avoid leaks · *FastAPI:* `BackgroundTasks`, and startup/shutdown hooks in `lifespan`
- [ ] [Strategy](02-Design-Patterns/14-strategy/1-notes.md) (Payment modes) ⭐⭐: pass functions or Protocol-typed objects, and swap them at runtime · *FastAPI:* `app.dependency_overrides` in tests swaps one implementation for another
- [ ] [Command](02-Design-Patterns/15-command/1-notes.md) (Undo/redo, queued tasks) ⭐: command objects with `execute()` / `undo()`, `functools.partial` for simple cases, undo/redo stacks as lists
- [ ] [State](02-Design-Patterns/16-state/1-notes.md) (Vending machine, order FSM) ⭐⭐: state classes plus an `Enum` for states, or a transition-table `dict` · *FastAPI:* rejecting invalid status changes (e.g. `PATCH /orders/{id}`) with a `409`
- [ ] [Iterator](02-Design-Patterns/17-iterator/1-notes.md) (Custom collections) ⭐: `__iter__` / `__next__`, generators and `yield`, `itertools` · *FastAPI:* `StreamingResponse` from a generator, and `yield` dependencies for setup/teardown
- [ ] [Template Method](02-Design-Patterns/18-template-method/1-notes.md) (Frameworks, hooks): a base class with an ABC skeleton method and overridable hook methods
- [ ] [Chain of Responsibility](02-Design-Patterns/19-chain-of-responsibility/1-notes.md) (Middleware, auth): linked handlers, or a list of callables processed in order · *FastAPI:* the middleware stack, and chained `Depends()` for auth (token → user → permission check)
- [ ] [Mediator](02-Design-Patterns/20-mediator/1-notes.md) (Chat rooms, air traffic): a central object that components hold a reference to
- [ ] [Visitor](02-Design-Patterns/21-visitor/1-notes.md) (AST traversal, compilers): `functools.singledispatch` / `singledispatchmethod` instead of double dispatch, and `ast.NodeVisitor`
- [ ] [Memento](02-Design-Patterns/22-memento/1-notes.md) (Snapshots, save states): `copy.deepcopy`, or a frozen `@dataclass` snapshot
- [ ] [Interpreter](02-Design-Patterns/23-interpreter/1-notes.md) (SQL parsers, regex): small expression-tree classes, the `ast` module, the `re` module

## Phase 3: Supporting Data Structures (1 Week)

6 topics.

### Week 5 — Data Structures for LLD

- [ ] [HashMap / HashSet](03-Supporting-Data-Structures/01-hashmap-and-hashset/1-notes.md): `dict`, `set`, `collections.defaultdict`, `Counter`. Implement `__hash__` and `__eq__` together on custom keys.
- [ ] [Doubly LinkedList](03-Supporting-Data-Structures/02-doubly-linked-list/1-notes.md): build a node class with `__slots__`. Know that `collections.OrderedDict` is backed by one, which is why `move_to_end` is O(1).
- [ ] [Priority Queue / Heap](03-Supporting-Data-Structures/03-priority-queue-and-heap/1-notes.md): `heapq` (min-heap only, so negate values for a max-heap, and use tuples or `@dataclass(order=True)` for ordering). Use `queue.PriorityQueue` when you need thread safety.
- [ ] [Stack & Queue](03-Supporting-Data-Structures/04-stack-and-queue/1-notes.md): `list` for stacks, `collections.deque` for queues (not `list.pop(0)`), `queue.Queue` across threads · *FastAPI:* `asyncio.Queue` inside `async` code
- [ ] [Trie](03-Supporting-Data-Structures/05-trie/1-notes.md): nested `dict`s, or a node class with `children: dict[str, Node]`
- [ ] [Mutex / Locks](03-Supporting-Data-Structures/06-mutex-and-locks/1-notes.md): `threading.Lock`, `RLock`, `Condition`, `Semaphore`, using `with lock:`. The GIL does **not** make compound operations atomic. · *FastAPI:* plain `def` endpoints run in a thread pool, so they need `threading.Lock`. `async def` endpoints share the event loop and need `asyncio.Lock` around any `await` in a critical section.

## Phase 4: LLD Problems (5 Weeks)

23 topics.

> For each problem, aim for: `Enum`s for types and states, `@dataclass` entities, ABC/Protocol interfaces, a service/manager class, a `main.py` demo, and a few `pytest` cases.

### Week 6 — Easy Problems

- [ ] [Parking Lot](04-LLD-Problems/01-parking-lot/1-notes.md) ⭐⭐: `Enum` for spot and vehicle types, Strategy for spot allocation and pricing, a `Lock` around spot assignment
- [ ] [Vending Machine](04-LLD-Problems/02-vending-machine/1-notes.md) ⭐⭐: the State pattern with an `Enum` plus state classes
- [ ] [Library Management](04-LLD-Problems/03-library-management/1-notes.md) ⭐: `@dataclass` for Book, Member and Loan, `datetime` for due dates and fines
- [ ] [Elevator System](04-LLD-Problems/04-elevator-system/1-notes.md) ⭐⭐: Strategy for scheduling, `heapq` for request queues, optionally `threading` per elevator
- [ ] [ATM](04-LLD-Problems/05-atm/1-notes.md): State pattern, Chain of Responsibility for dispensing notes
- [ ] [Hotel Booking](04-LLD-Problems/06-hotel-booking/1-notes.md): date-range overlap checks with `datetime.date`, a `Lock` to prevent double booking

### Weeks 7–8 — Intermediate Problems

- [ ] [Chess / Snake & Ladder](04-LLD-Problems/07-chess-and-snake-and-ladder/1-notes.md) ⭐⭐: a piece class hierarchy with move-validation polymorphism, `random` for dice (seeded for tests)
- [ ] [Splitwise / Expense Sharing](04-LLD-Problems/08-splitwise/1-notes.md) ⭐⭐: Strategy for split types, `decimal.Decimal` for money (never `float`), balance simplification with heaps
- [ ] [Ride Sharing (Uber)](04-LLD-Problems/09-ride-sharing/1-notes.md) ⭐⭐: Strategy for matching and pricing, Observer for trip updates — *Note: can be asked in both LLD and HLD rounds*
- [ ] [Movie Ticket Booking](04-LLD-Problems/10-movie-ticket-booking/1-notes.md) ⭐⭐: seat locking with `threading.Lock` and timeouts, `Enum` for seat status
- [ ] [PhoneBook](04-LLD-Problems/11-phonebook/1-notes.md) ⭐⭐: a Trie for prefix search, `dict` indexes for lookup
- [ ] [Food Delivery (Swiggy)](04-LLD-Problems/12-food-delivery/1-notes.md) ⭐: an order State machine, Observer for notifications
- [ ] [E-commerce Cart](04-LLD-Problems/13-e-commerce-cart/1-notes.md): `decimal.Decimal` pricing, Strategy for discounts and coupons
- [ ] [Notification System](04-LLD-Problems/14-notification-system/1-notes.md): Observer plus Strategy per channel (email, SMS, push), `queue.Queue` for async dispatch · *FastAPI:* sending via `BackgroundTasks` after the response
- [ ] [Cache System (LRU)](04-LLD-Problems/15-lru-cache/1-notes.md) ⭐: `OrderedDict` with `move_to_end` / `popitem(last=False)`. Also be able to hand-build it with a `dict` plus a doubly linked list. Know `functools.lru_cache`.

### Weeks 9–10 — Advanced Problems

- [ ] [Logging Framework](04-LLD-Problems/16-logging-framework/1-notes.md) ⭐⭐: Singleton logger, Chain of Responsibility for levels, Strategy for sinks. Compare your design with the stdlib `logging` module (handlers, formatters, filters). · *FastAPI:* request-logging middleware with a request ID in each log line
- [ ] [Rate Limiter](04-LLD-Problems/17-rate-limiter/1-notes.md) ⭐⭐: token bucket and sliding window using `time.monotonic()`, `collections.deque` of timestamps, a `Lock` for thread safety · *FastAPI:* applied as middleware or a dependency that returns `429 Too Many Requests`
- [ ] [Payment Gateway](04-LLD-Problems/18-payment-gateway/1-notes.md) ⭐⭐: Adapter per provider, a State machine for transactions, idempotency keys, `decimal.Decimal` · *FastAPI:* reading an `Idempotency-Key` header so a retried request doesn't charge twice
- [ ] [Search Autocomplete](04-LLD-Problems/19-search-autocomplete/1-notes.md) ⭐: a Trie with top-k results per node via `heapq`
- [ ] [File System](04-LLD-Problems/20-file-system/1-notes.md): the Composite pattern for files and directories, path parsing with `str.split("/")`
- [ ] [Job Scheduler](04-LLD-Problems/21-job-scheduler/1-notes.md): `heapq` keyed by run time, worker threads via `concurrent.futures.ThreadPoolExecutor`, `threading.Event` for shutdown · *FastAPI:* starting and stopping the worker in `lifespan`
- [ ] [Event Sourcing Model](04-LLD-Problems/22-event-sourcing/1-notes.md): an append-only event list of frozen `@dataclass`es, state rebuilt by replay, Memento for snapshots
- [ ] [Pub-Sub Engine](04-LLD-Problems/23-pub-sub-engine/1-notes.md): Observer with topic → subscribers `dict`, `queue.Queue` per subscriber, or `asyncio.Queue` for an async version · *FastAPI:* pushing published messages to clients over WebSockets

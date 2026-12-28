# Abstract Factory

**Phase 2 · Week 2 — Creational Patterns** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

**Abstract Factory creates a whole *family* of objects that belong together,** so you can't mix parts from different families by accident.

Factory Method answers "which one thing?". Abstract Factory answers "which matching *set*?".

## Start from what you know: cloud clients

```python
storage = S3Storage()            # AWS
queue = PubSubQueue()            # Google Cloud ❌ wrong family
secrets = AwsSecrets()           # AWS
```

Nothing stops this mix. Each choice was made separately, possibly in different files.

## Step 1 — An interface for each part

```python
class Storage(ABC):
    @abstractmethod
    def save(self, name: str) -> str: ...

class Queue(ABC):
    @abstractmethod
    def publish(self, message: str) -> str: ...
```

## Step 2 — One factory interface for the whole family

```python
class CloudFactory(ABC):
    @abstractmethod
    def create_storage(self) -> Storage: ...

    @abstractmethod
    def create_queue(self) -> Queue: ...
```

## Step 3 — One concrete factory per family

```python
class AwsFactory(CloudFactory):
    def create_storage(self) -> Storage:
        return S3Storage()

    def create_queue(self) -> Queue:
        return SqsQueue()

class GcpFactory(CloudFactory):
    def create_storage(self) -> Storage:
        return GcsStorage()

    def create_queue(self) -> Queue:
        return PubSubQueue()
```

## Step 4 — Choose the family once

```python
class ReportJob:
    def __init__(self, cloud: CloudFactory):
        self._storage = cloud.create_storage()
        self._queue = cloud.create_queue()

ReportJob(AwsFactory())          # everything is AWS
ReportJob(GcpFactory())          # everything is GCP
```

One decision at startup, and the parts always match.

```mermaid
classDiagram
    CloudFactory <|-- AwsFactory
    CloudFactory <|-- GcpFactory
    AwsFactory ..> S3Storage
    AwsFactory ..> SqsQueue
    GcpFactory ..> GcsStorage
    GcpFactory ..> PubSubQueue
```

## Factory Method or Abstract Factory?

| | Factory Method | Abstract Factory |
|---|---|---|
| Creates | One product | Several matching products |
| How | A method that subclasses override | An object you pass in |
| Easy to add | A new product type | A new family |
| Hard to add | — | A new *kind* of product: every factory changes |

**Check the core:** close this file and write two families with two products each, plus one class that uses either.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### A lighter Python version

A frozen dataclass of classes does the same job:

```python
@dataclass(frozen=True)
class Cloud:
    storage: type[Storage]
    queue: type[Queue]

AWS = Cloud(storage=S3Storage, queue=SqsQueue)
AWS.storage()
```

It's shorter, and the family is still defined in one place. Use the class version when creating a part needs logic.

### The weak spot

Adding a `create_secrets()` method means editing every factory. The pattern is worth it when the set of *kinds* is stable and the *families* vary.

### Common mistakes

- **Using it for a single product.** That's a plain factory.
- **Client code calling a concrete class** "just this once". The mix-ups come back.

### In interviews

- The classic example is a UI toolkit: `Button` and `Checkbox` for Windows and Mac, or for light and dark themes.
- In LLD problems it's rare. Mention it when parts must match: test vs live payment clients, or regional tax and invoice rules.

### FastAPI connection

A single `get_cloud()` dependency that returns one family beats three separate dependencies that each read the settings. Tests override one thing and get a full set of fakes.

## Self-check

- [ ] Can I explain "family of objects" with an example?
- [ ] Can I say what's easy and what's hard to add?
- [ ] Can I explain how it differs from Factory Method?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a UI toolkit
2. Refactor scattered region checks
3. Build a game world
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

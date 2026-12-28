"""Abstract Factory in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

from abc import ABC, abstractmethod


# Step 1: an interface for each kind of part.
class Storage(ABC):
    @abstractmethod
    def save(self, name: str) -> str: ...


class Queue(ABC):
    @abstractmethod
    def publish(self, message: str) -> str: ...


class S3Storage(Storage):
    def save(self, name: str) -> str:
        return f"s3://{name}"


class SqsQueue(Queue):
    def publish(self, message: str) -> str:
        return f"sqs <- {message}"


class GcsStorage(Storage):
    def save(self, name: str) -> str:
        return f"gs://{name}"


class PubSubQueue(Queue):
    def publish(self, message: str) -> str:
        return f"pubsub <- {message}"


# Steps 2 and 3: one factory per family.
class CloudFactory(ABC):
    @abstractmethod
    def create_storage(self) -> Storage: ...

    @abstractmethod
    def create_queue(self) -> Queue: ...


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


# Step 4: the client picks a family once.
class ReportJob:
    def __init__(self, cloud: CloudFactory) -> None:
        self._storage = cloud.create_storage()
        self._queue = cloud.create_queue()

    def run(self, name: str) -> str:
        return self._queue.publish(self._storage.save(name))


def main() -> None:
    print("Demo: the same job on two clouds, with matching parts")
    for factory in (AwsFactory(), GcpFactory()):
        print(f"  {type(factory).__name__}: {ReportJob(factory).run('q1.pdf')}")


if __name__ == "__main__":
    main()

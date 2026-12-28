"""Mediator in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

class ChatRoom:
    """The mediator: all the rules about who hears what live here."""

    def __init__(self) -> None:
        self._users: dict[str, "User"] = {}
        self._muted: set[str] = set()

    def join(self, user: "User") -> None:
        if user.name in self._users:
            raise ValueError(f"{user.name} is already here")
        self._users[user.name] = user
        user.room = self

    def mute(self, name: str) -> None:
        self._muted.add(name)

    def send(self, sender: str, text: str, to: str | None = None) -> None:
        if sender in self._muted:
            return
        if to is not None:
            self._users[to].receive(sender, f"(private) {text}")
            return
        for name, user in self._users.items():
            if name != sender:
                user.receive(sender, text)


class User:
    """A colleague: knows the room, never the other users."""

    def __init__(self, name: str) -> None:
        self.name = name
        self.room: ChatRoom | None = None

    def say(self, text: str, to: str | None = None) -> None:
        if self.room is None:
            raise RuntimeError("join a room first")
        self.room.send(self.name, text, to)

    def receive(self, sender: str, text: str) -> None:
        print(f"  {self.name} <- {sender}: {text}")


def main() -> None:
    room = ChatRoom()
    asha, ravi, mira = User("asha"), User("ravi"), User("mira")
    for user in (asha, ravi, mira):
        room.join(user)

    print("Demo 1: everyone else hears it")
    asha.say("hello")

    print("\nDemo 2: a private message")
    ravi.say("lunch?", to="mira")

    print("\nDemo 3: muting is a room rule, so User didn't change")
    room.mute("ravi")
    ravi.say("can anyone hear me?")
    print("  (nothing delivered)")


if __name__ == "__main__":
    main()

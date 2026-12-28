"""ATM in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

from abc import ABC, abstractmethod


class ATMError(Exception):
    pass


class HardwareError(ATMError):
    pass


# The bank is another system: the ATM knows only this interface.
class Bank(ABC):
    @abstractmethod
    def verify_pin(self, card: str, pin: str) -> bool: ...

    @abstractmethod
    def is_blocked(self, card: str) -> bool: ...

    @abstractmethod
    def balance(self, card: str) -> int: ...

    @abstractmethod
    def withdraw(self, card: str, amount: int) -> None: ...

    @abstractmethod
    def refund(self, card: str, amount: int) -> None: ...


class InMemoryBank(Bank):
    MAX_ATTEMPTS = 3

    def __init__(self, accounts: dict[str, tuple[str, int]]) -> None:
        self._pins = {card: pin for card, (pin, _) in accounts.items()}
        self._balances = {card: balance for card, (_, balance) in accounts.items()}
        self._failures = dict.fromkeys(accounts, 0)

    def is_blocked(self, card: str) -> bool:
        return self._failures.get(card, 0) >= self.MAX_ATTEMPTS

    def verify_pin(self, card: str, pin: str) -> bool:
        if self.is_blocked(card) or self._pins.get(card) != pin:
            self._failures[card] = self._failures.get(card, 0) + 1
            return False
        self._failures[card] = 0
        return True

    def balance(self, card: str) -> int:
        return self._balances[card]

    def withdraw(self, card: str, amount: int) -> None:
        if amount > self._balances[card]:
            raise ATMError("insufficient balance")
        self._balances[card] -= amount

    def refund(self, card: str, amount: int) -> None:
        self._balances[card] += amount


class CashDispenser:
    def __init__(self, notes: dict[int, int]) -> None:
        self._notes = dict(sorted(notes.items(), reverse=True))
        self.jammed = False

    def plan(self, amount: int) -> dict[int, int]:
        if amount <= 0:
            raise ATMError("enter a positive amount")
        plan = {}
        for value, count in self._notes.items():
            used = min(amount // value, count)
            if used:
                plan[value] = used
                amount -= used * value
        if amount:
            raise ATMError("can't pay out this amount")
        return plan

    def pay_out(self, plan: dict[int, int]) -> None:
        if self.jammed:
            raise HardwareError("the dispenser is jammed")
        for value, count in plan.items():
            self._notes[value] -= count


# Each state allows some actions; the parent refuses the rest.
class State:
    def insert_card(self, atm: "ATM", card: str) -> None:
        raise ATMError("a card is already inserted")

    def enter_pin(self, atm: "ATM", pin: str) -> None:
        raise ATMError("not possible now")

    def balance(self, atm: "ATM") -> int:
        raise ATMError("enter your PIN first")

    def withdraw(self, atm: "ATM", amount: int) -> dict[int, int]:
        raise ATMError("enter your PIN first")

    def eject(self, atm: "ATM") -> None:
        atm.state = Idle()


class Idle(State):
    def insert_card(self, atm: "ATM", card: str) -> None:
        if atm.bank.is_blocked(card):
            raise ATMError("this card is blocked")
        atm.state = CardInserted(card)

    def eject(self, atm: "ATM") -> None:
        raise ATMError("there is no card")


class CardInserted(State):
    def __init__(self, card: str) -> None:
        self._card = card

    def enter_pin(self, atm: "ATM", pin: str) -> None:
        if atm.bank.verify_pin(self._card, pin):
            atm.state = Authenticated(self._card)
            return
        if atm.bank.is_blocked(self._card):
            atm.state = Idle()
            raise ATMError("too many attempts, card blocked")
        raise ATMError("wrong PIN")


class Authenticated(State):
    def __init__(self, card: str) -> None:
        self._card = card

    def balance(self, atm: "ATM") -> int:
        return atm.bank.balance(self._card)

    def withdraw(self, atm: "ATM", amount: int) -> dict[int, int]:
        notes = atm.dispenser.plan(amount)      # 1. possible at all?
        atm.bank.withdraw(self._card, amount)   # 2. charge
        try:
            atm.dispenser.pay_out(notes)        # 3. pay out, or undo step 2
        except HardwareError:
            atm.bank.refund(self._card, amount)
            raise
        return notes


class ATM:
    def __init__(self, bank: Bank, dispenser: CashDispenser) -> None:
        self.bank = bank
        self.dispenser = dispenser
        self.state: State = Idle()

    def insert_card(self, card: str) -> None:
        self.state.insert_card(self, card)

    def enter_pin(self, pin: str) -> None:
        self.state.enter_pin(self, pin)

    def balance(self) -> int:
        return self.state.balance(self)

    def withdraw(self, amount: int) -> dict[int, int]:
        return self.state.withdraw(self, amount)

    def eject(self) -> None:
        self.state.eject(self)


def main() -> None:
    bank = InMemoryBank({"card-1": ("1234", 10_000), "card-2": ("9999", 500)})
    dispenser = CashDispenser({2000: 2, 500: 5, 100: 10})
    atm = ATM(bank, dispenser)

    def attempt(label: str, action) -> None:
        try:
            result = action()
            print(f"  {label}: {'ok' if result is None else result}")
        except ATMError as error:
            print(f"  {label}: refused ({error})")

    print("Demo 1: a normal visit")
    attempt("withdraw without a card", lambda: atm.withdraw(100))
    attempt("insert card", lambda: atm.insert_card("card-1"))
    attempt("PIN", lambda: atm.enter_pin("1234"))
    attempt("withdraw 2700", lambda: atm.withdraw(2700))
    attempt("withdraw 150", lambda: atm.withdraw(150))
    attempt("balance", atm.balance)

    print("\nDemo 2: the dispenser jams after charging, so the money is refunded")
    dispenser.jammed = True
    attempt("withdraw 500", lambda: atm.withdraw(500))
    attempt("balance", atm.balance)
    attempt("eject", atm.eject)

    print("\nDemo 3: three wrong PINs")
    attempt("insert card", lambda: atm.insert_card("card-2"))
    for _ in range(3):
        attempt("PIN", lambda: atm.enter_pin("0000"))
    attempt("insert it again", lambda: atm.insert_card("card-2"))


if __name__ == "__main__":
    main()

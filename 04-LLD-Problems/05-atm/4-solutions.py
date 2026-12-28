"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

from abc import ABC, abstractmethod


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. A wrong PIN still sets self.card, and withdraw() never checks that the
#      login succeeded.
#   2. The balance isn't checked, so it can go negative.
#   3. If the amount can't be paid exactly, the account is already charged and
#      notes are gone from the count, but the user gets nothing.
#   4. tries is counted per machine, not per card: different users add up, it
#      isn't reset after a correct PIN, and "blocked" blocks nothing.
#   5. The notes are used in dict order, which may not be largest first.
# ---------------------------------------------------------------------------
class ATMError(Exception):
    pass


class CardAccount:
    MAX_TRIES = 3

    def __init__(self, pin: str, balance: int) -> None:
        self._pin = pin
        self._tries = 0
        self.balance = balance

    def check_pin(self, pin: str) -> None:
        if self._tries >= self.MAX_TRIES:
            raise ATMError("blocked")
        if pin != self._pin:
            self._tries += 1
            raise ATMError("wrong pin")
        self._tries = 0


class ATM:
    def __init__(self, accounts: dict[str, CardAccount], notes: dict[int, int]) -> None:
        self._accounts = accounts
        self._notes = dict(sorted(notes.items(), reverse=True))
        self._current: CardAccount | None = None

    def login(self, card: str, pin: str) -> None:
        self._current = None
        account = self._accounts[card]
        account.check_pin(pin)
        self._current = account

    def withdraw(self, amount: int) -> dict[int, int]:
        if self._current is None:
            raise ATMError("log in first")
        if amount > self._current.balance:
            raise ATMError("insufficient balance")
        plan, rest = {}, amount
        for value, available in self._notes.items():
            count = min(rest // value, available)
            if count:
                plan[value] = count
                rest -= count * value
        if rest:
            raise ATMError("can't pay out this amount")
        self._current.balance -= amount
        for value, count in plan.items():
            self._notes[value] -= count
        return plan


# ---------------------------------------------------------------------------
# Exercise 2: one class per transaction
# ---------------------------------------------------------------------------
class Account:
    def __init__(self, balance: int, daily_limit: int) -> None:
        self._balance = balance
        self._limit_left = daily_limit
        self._log: list[tuple[str, int]] = []

    @property
    def balance(self) -> int:
        return self._balance

    @property
    def log(self) -> tuple[tuple[str, int], ...]:
        return tuple(self._log)

    def take(self, kind: str, amount: int) -> None:
        """Used by every transaction that moves money out."""
        if amount > self._balance:
            raise ValueError("insufficient")
        if amount > self._limit_left:
            raise ValueError("over the daily limit")
        self._balance -= amount
        self._limit_left -= amount
        self._log.append((kind, amount))

    def add(self, kind: str, amount: int) -> None:
        self._balance += amount
        self._log.append((kind, amount))


class Transaction(ABC):
    @abstractmethod
    def execute(self, account: Account) -> int: ...


class ShowBalance(Transaction):
    def execute(self, account: Account) -> int:
        return account.balance


class MoneyTransaction(Transaction):
    def __init__(self, amount: int) -> None:
        if amount <= 0:
            raise ValueError("amount must be positive")
        self._amount = amount


class Withdraw(MoneyTransaction):
    def execute(self, account: Account) -> int:
        account.take("withdraw", self._amount)
        return account.balance


class Deposit(MoneyTransaction):
    def execute(self, account: Account) -> int:
        account.add("deposit", self._amount)
        return account.balance


class Transfer(MoneyTransaction):
    def __init__(self, amount: int, target: Account) -> None:
        super().__init__(amount)
        self._target = target

    def execute(self, account: Account) -> int:
        account.take("transfer out", self._amount)
        self._target.add("transfer in", self._amount)
        return account.balance


# ---------------------------------------------------------------------------
# Exercise 3: journal, refund, recovery
# ---------------------------------------------------------------------------
class ConnectionLost(Exception):
    pass


class DispenserFailed(Exception):
    pass


class PowerCut(BaseException):
    """Simulates the machine stopping: nothing in the program may catch it."""


class Bank:
    def __init__(self, balance: int) -> None:
        self.balance = balance
        self._charged: dict[str, int] = {}
        self._refunded: set[str] = set()
        self.fail_after: set[str] = set()  # "withdraw" or "refund"

    def withdraw(self, request_id: str, amount: int) -> None:
        if request_id not in self._charged:
            self._charged[request_id] = amount
            self.balance -= amount
        self._maybe_fail("withdraw")

    def refund(self, request_id: str) -> None:
        if request_id in self._charged and request_id not in self._refunded:
            self._refunded.add(request_id)
            self.balance += self._charged[request_id]
        self._maybe_fail("refund")

    def _maybe_fail(self, call: str) -> None:
        if call in self.fail_after:
            self.fail_after.remove(call)
            raise ConnectionLost(call)


class Dispenser:
    def __init__(self) -> None:
        self.paid = 0
        self.error: BaseException | None = None

    def pay_out(self, amount: int) -> None:
        if self.error is not None:
            raise self.error
        self.paid += amount


class Withdrawal:
    def __init__(self, bank: Bank, dispenser: Dispenser, journal: list[tuple[str, str]]) -> None:
        self._bank = bank
        self._dispenser = dispenser
        self._journal = journal  # on disk in real life

    def _write(self, request_id: str, step: str) -> None:
        self._journal.append((request_id, step))

    def run(self, request_id: str, amount: int) -> bool:
        self._write(request_id, "started")
        self._write(request_id, "charging")
        try:
            self._bank.withdraw(request_id, amount)
        except ConnectionLost:
            self._refund(request_id)  # maybe charged, maybe not: refund is safe
            return False
        self._write(request_id, "paying")
        try:
            self._dispenser.pay_out(amount)
        except DispenserFailed:
            self._write(request_id, "charging")  # we know no cash came out
            self._refund(request_id)
            return False
        self._write(request_id, "done")
        return True

    def _refund(self, request_id: str) -> None:
        try:
            self._bank.refund(request_id)
        except ConnectionLost:
            return  # the last step stays "charging", so recover() tries again
        self._write(request_id, "refunded")

    def recover(self) -> list[str]:
        """Finish what was interrupted. Returns requests a person must check."""
        last_step = dict(self._journal)  # later entries replace earlier ones
        for request_id, step in last_step.items():
            if step == "charging":
                self._refund(request_id)
        return [request_id for request_id, step in last_step.items() if step == "paying"]


def main() -> None:
    print("Exercise 1: safe withdrawals")
    atm = ATM({"a": CardAccount("1", 1000), "b": CardAccount("2", 50)}, {100: 5, 500: 1})
    for card, pin, amount in (("a", "x", 100), ("a", "1", 150), ("b", "2", 100), ("a", "1", 700)):
        try:
            atm.login(card, pin)
            print(f"  {card} withdraws {amount}: {atm.withdraw(amount)}")
        except ATMError as error:
            print(f"  {card} withdraws {amount}: refused ({error})")

    print("\nExercise 2: transactions as classes")
    account, savings = Account(1000, daily_limit=500), Account(0, daily_limit=0)
    for transaction in (Withdraw(300), Transfer(300, savings), Transfer(200, savings), Deposit(50), ShowBalance()):
        try:
            print(f"  {type(transaction).__name__}: {transaction.execute(account)}")
        except ValueError as error:
            print(f"  {type(transaction).__name__}: refused ({error})")
    assert savings.balance == 200 and len(account.log) == 3

    print("\nExercise 3: failures")
    bank, dispenser, journal = Bank(1000), Dispenser(), []
    atm_flow = Withdrawal(bank, dispenser, journal)
    assert atm_flow.run("r1", 100) and bank.balance == 900

    bank.fail_after = {"withdraw"}  # charged, then the connection is lost
    assert not atm_flow.run("r2", 100) and bank.balance == 900

    dispenser.error, bank.fail_after = DispenserFailed(), {"refund"}
    assert not atm_flow.run("r3", 100)
    assert atm_flow.recover() == [] and atm_flow.recover() == [] and bank.balance == 900

    dispenser.error = PowerCut()
    try:
        atm_flow.run("r4", 100)
    except PowerCut:
        pass
    print(f"  to check by hand: {Withdrawal(bank, dispenser, journal).recover()}")
    assert bank.balance == 800 and dispenser.paid == 100


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. Why charge first?
   If the second step fails, we can fix a wrong charge with a refund. We
   can't take back cash. So the step that can't be undone goes last.

2. Why does State fit here?
   The same buttons behave very differently without a card, before the PIN
   and after it, and the state carries data: which card is inserted. The
   vending machine has only two states that differ in one number.

3. Where are wrong PINs counted?
   In the bank, per card. If each machine counted, someone could try three
   PINs at every ATM in the city.

4. A power cut after charging?
   The journal shows that charging began but paying out didn't, so at startup
   the ATM refunds that request. Request ids make the refund safe to repeat.
   If paying out had begun, a person must compare the cash count.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)

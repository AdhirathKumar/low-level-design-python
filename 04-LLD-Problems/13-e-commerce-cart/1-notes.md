# E-commerce Cart

**Phase 4 · Weeks 7–8 — Intermediate Problems** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The problem

Design the shopping cart of an online shop.

1. Add products, change quantities, remove products.
2. The cart shows prices, discounts, tax and the total.
3. Discounts come in several kinds: percentage, fixed amount, buy X get Y, coupons with a minimum value.
4. Some discounts can be combined, others can't.
5. At checkout, stock and prices are checked again and an order is created.

**Out of scope:** payment, shipping, returns.

> **Stop here and try it first.** Design and code it yourself in `practice/`, for 60 to 90 minutes. Then read on and compare. You'll learn far more from the differences than from reading the answer.

## Questions to ask first

- Does adding a product reserve stock? *(No. Only checkout does.)*
- What if a price changes while the product is in the cart? *(The cart shows the new price and tells the user.)*
- Is tax calculated before or after discounts? *(After.)*

## Finding the classes

| Class | Responsibility |
|---|---|
| `Product` | Id, name, price |
| `Cart` | Product ids and quantities. **No prices** |
| `Promotion` (interface) | Looks at the lines and suggests discounts |
| `PricingEngine` | Combines everything into a `Quote` |
| `Quote` | The result: lines, discounts, tax, total. Immutable |
| `Checkout` | Checks stock and prices, and creates the order |

## The key decisions

**The cart stores intent, not prices.** It holds `{product_id: quantity}`. Prices are looked up when a quote is made, so they're never out of date.

**A quote is a value.** It's calculated from the cart, the prices and the promotions. Nothing changes when you ask for it twice, which makes pricing easy to test:

```python
quote = engine.quote(cart)        # same input, same output
```

**Promotions are strategies that return discounts,** and don't change the cart:

```python
class Promotion(ABC):
    @abstractmethod
    def discount(self, lines: list[Line]) -> int: ...
```

**Combining rules are explicit.** Promotions marked `stackable` are all applied. Of the others, only the best one counts. This decision belongs to the engine, not to single promotions.

**Checkout compares quotes.** The user agreed to a total. If a new quote gives a different one, stop and show it.

**Check the core:** close this file and explain why `Cart` has no `total` field.

---

## Going deeper

### Order of discounts

10 % off and then 50 off isn't the same as 50 off and then 10 %. Decide on an order, write it down, and test it. The example calculates each discount from the *original* lines and adds them up, so the order doesn't matter. The total never drops below zero.

### Follow-ups to expect

- **Guest cart and login:** merge the two carts. Exercise 3.
- **Coupons that can be used once:** a check at checkout, in the same transaction as the order.
- **Save for later:** a second list of the same type.
- **Reserve stock:** a hold with an end time, as in Movie Ticket Booking.

### Common mistakes

- Storing `cart.total` and updating it on each change. One day a path forgets.
- Promotions that change prices in the cart, so applying one twice doubles it.
- Money in `float`.
- Trusting a total sent by the browser.

### Concurrency

One user may have two tabs open. Checkout must check and reduce the stock in one step, and an idempotency key stops a double click from creating two orders.

### As a FastAPI service

`PUT /cart/items/{product_id}`, `GET /cart/quote`, `POST /checkout` with the total the user saw. A mismatch returns `409` with the new quote.

## Self-check

- [ ] Can I explain "store intent, not prices"?
- [ ] Can I add a new promotion without editing the engine?
- [ ] Can I explain what checkout must check again?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a cart
2. Refactor discount rules
3. Build cart merging
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.

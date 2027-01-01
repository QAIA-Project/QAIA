# Hollow tests and their repair

## Any error will do

```python
with pytest.raises(Exception):        # AttributeError from a typo passes too
    account.widthdraw(500)
```
Repair: the exact type and message, and the state afterwards.
```python
with pytest.raises(InsufficientFunds):
    account.withdraw(500)
assert account.balance == 100
```

## The assertion that may never run

```python
try: register(age=12)
except ValidationError as e: assert "age" in str(e)      # no error, no assertion, green
```
Same family: `if (await banner.isVisible()) expect(...)`, `for (const r of rows) expect(...)` with no rows, a promise without `await`,
`expect(x)` without a matcher.

## The test of the mock

A mock replaces a neighbour, never the thing tested. Look at what is patched and where: patching the name in another module may
have no effect at all, which is a different defect.

## The copied formula

`assert invoice.total == sum(l.price * l.qty for l in invoice.lines)` agrees with every mistake in the formula. Repair: a small
example calculated by hand, `assert invoice.total == Decimal("59.97")`.

## Refusals proven by something else

"After 5 wrong passwords the account is locked", tested with a sixth wrong password: the answer is an error with or without the lock. The
refusal is proven only by an attempt that would have succeeded: the right password. The same goes for rights (use an object that exists)
and for limits (use a request that is valid in every other way).

## Time proven from far away

"Locked for 15 minutes", tested after one hour: any duration up to an hour passes. Test just before and just after.

## Shared state

A fixture created once per module or file and changed by tests: run one alone, run them in reverse. What breaks shows the
dependency. Also check what the state is when each assertion runs: after the removal the cart is empty, so the "total" test compares zero.

## Gherkin

- `Then it works`, `Then the result is correct`: nobody can say when it fails.
- `When` with several actions: which one is tested?
- A scenario that describes clicks and not behaviour breaks at each redesign.
- An outline whose rows all sit in the same partition.

## Expected values changed together with the code

Ask for the requirement behind each changed value. Without it, the tests only say that the code does what it does.

## When the suite is good

Say so first. Then the one or two cases that would add the most, usually an exact limit. Do not ask for a rewrite.

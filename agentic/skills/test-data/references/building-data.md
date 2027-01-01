# Building test data

## A factory

```python
def customer(**over):
    n = next(counter)
    data = {"email": f"cust-{RUN}-{WORKER}-{n}@example.test", "name": "Zoë O'Connor-Łuk", "country": "FR", **over}
    return api.post("/customers", json=data).json()

def customer_with_orders(paid=2, refunded=1):
    c = customer()
    for i in range(paid + refunded):
        o = order(c, amount=1000 + i)
        pay(o)
        if i >= paid: refund(o)
    return c
```
Defaults are valid and ordinary. A test states only what matters to it: whoever reads it sees why it passes. Names say the state
(`customer_with_orders(refunded=1)`), not a number of a fixture.

From a large dump: list what the tests really read, replace one test after the other, and delete the dump when nobody reads it.

## Masking, by kind of column

| Kind | Weak | Better |
|---|---|---|
| Name | Same word for all | Taken from a list, by a keyed calculation on the original, with accents, doubles and long ones |
| E-mail, phone | Plain hash | Invented, in reserved domains and ranges (`example.test`), consistent by key |
| Bank account, card | Random digits | Valid with their check digits, from test ranges, same replacement in every table |
| Date of birth | Kept | Moved by a random number of days, age group kept if a rule needs it |
| Postcode | Kept | Cut to the area, or exchanged between rows |
| Free text | Kept or searched by pattern | Replaced entirely |
| Identifiers | Kept | New, same in all tables |

The key of the calculation is a secret and never reaches the test environment. Check the result: try to find three colleagues in it.

## Dates and periods

States that subscriptions, leave, bookings and invoices need: begun on the 31st, 29 February, last moment before the end, first moment after, renewal refused,
cancelled during the trial, stopped then taken again. Ways to get there, best first:

1. A clock that can be set in the product, for each organisation or request.
2. Creation with a date in the past, by a function reserved for test environments.
3. Short periods by configuration (minutes instead of days): proves the mechanism, not the calendar.
4. Writing the date in the database: all related dates together, and a note about what is skipped.

Calendar rules themselves are tested at unit level, without a database.

## Volumes

Lists with 0, 1, one page, one page plus one, thousands. Production has skew: one customer with 40,000 orders. Keep one such case.

## Table of states

| Case | State | Created by | Unique by | Clock |
|---|---|---|---|---|
| Refund on last day | Paid order, 30 days old | API, then date function | Customer | Needed: gap |
| Empty list | Customer without order | API | Customer | - |

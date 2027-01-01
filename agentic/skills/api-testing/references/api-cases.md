# API cases in depth

## Idempotency keys

| Case | Expected |
|---|---|
| First call | Created, one object |
| Same key, same body, later | Same answer as the first time, still one object, one effect |
| Same key, **different** body | Refused as the description says, first object unchanged |
| Two identical calls at the same time | One object. The second waits, repeats the answer, or is told to retry |
| Key missing | As described, otherwise a question |
| Same key from another customer | Independent: never shows the first customer's object |
| First call failed | Is the failure remembered, or may the key be used again? A question |
| Lifetime of a key | A question when not written |

"Same answer" means the same identifier, not only the same status.

## Parallel calls

```python
with ThreadPoolExecutor(2) as pool:
    answers = list(pool.map(lambda _: post_transfer(key, body), range(2)))
accepted = [a for a in answers if a.ok]                    # the other may be told to retry
assert len({a.json()["id"] for a in accepted}) == 1       # at least one accepted, one object
assert balance(sender) == start - body["amount"]          # debited once
```
Repeat it: one green run of a race proves little. Say so in the report.

## Webhooks you receive

- **Signature**: computed on the bytes received. Good signature accepted; one byte changed refused; absent refused; the same content
  written with other spaces or order refused; secret being replaced, old and new accepted for the announced time.
- **Old message sent again**: refused when the signature covers a time. When it does not, say that replay cannot be detected and ask.
- **Delivered twice**, one after the other and at the same time: one effect, success both times.
- **Out of order**: for each pair that makes sense, the final state is the right one.
- **Unknown type or unknown object**: answered so that the sender does not insist for days, and recorded.
- **Answer first, work later**: if the process dies after the answer, is the message still somewhere? If the work fails, who sees it?
- **Slow work**: the answer leaves before the sender's limit.

## Pagination

Create more than two pages. Collect all pages: no double, none missing, right order. Then, between two pages, add an item at the top,
change one so that it leaves the filter, delete one. With equal sort values, check that the order is stable. Change the filter while
keeping the cursor: a question when not described.

## Partial update

`{}` changes nothing. `{"note": null}` clears. `{"note": ""}` is a third case. Unknown field: refused or ignored, as described. Nested
object: replaced or merged?

## Asynchronous work (202)

The link to follow works, the states come in a possible order, failure is a final state with a reason, the same request twice, and a limit
after which the test gives up with a clear message.

## GraphQL

Errors come with status 200: check `errors`. Rights on **fields** and on nested objects reached from an allowed one. Very deep or very wide
queries. Mutation twice. Null on a non-null field.

## gRPC

Status codes, deadline exceeded and what was done anyway, cancelled stream, unknown fields from a newer client.

## Files

Empty, at the limit, just over, wrong type with the right extension, name with accents or `../`, interrupted upload, download by someone
else.

## Worked example

`POST /transfers {amount: 1..100000 cents}`, 201, 422 insufficient funds. In order of harm:

1. Two transfers at once that together exceed the balance: one 201, one 422, balance never below zero.
2. Transfer from an account of another customer: refused, both balances unchanged. Code not described: question.
3. 422: balance and list of transfers unchanged.
4. 1 and 100000 accepted; 0, 100001, -5, 10.5, "10", null refused, nothing created.
5. 201: body follows the schema, `GET` by the returned id gives the same object, sender minus amount, receiver plus amount.

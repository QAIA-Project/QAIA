# Expected results that come from a standard

Use this page when a field follows a published standard. The standard gives the awkward values **and** the right answer. Cite it in the case.

Ask first whether the product means to follow it: some deliberately refuse what the standard accepts. The requirement wins over the standard, and the difference is worth a question.
All values below are public test values.

## Payment cards (ISO/IEC 7812, Luhn check digit)

| Value | Result |
|---|---|
| `4111 1111 1111 1111`, `4012 8888 8888 1881` (Visa), `5555 5555 5555 4444` (Mastercard), `3782 822463 10005` (Amex, 15 digits), `6011 1111 1111 1117` (Discover) | Valid |
| `4111 1111 1111 1112`, `1234 5678 9012 3456` | Check digit wrong |
| `0000 0000 0000 0000` | Check digit right, no network starts with 0: refused by the prefix only |

Also: empty, letters, one digit missing or too many. Accept only when the check digit, the length for the network and the network itself are right. Which networks? A question when not written.

## Dates and times (ISO 8601)

- `2024-02-29` exists. `2023-02-29`, `2100-02-29` and `2023-04-31` do not. `2000-02-29` exists.
- `2023-01-01T00:00:00Z` and `2023-01-01T00:00:00+02:00` are two different moments, and two different days in some zones.
- Day 366 exists in leap years only. Week 1 can begin in the previous year: 2024-12-30 is in week 1 of 2025.
- `24:00` depends on the edition of the standard: a question.

## E-mail addresses (RFC 5321 and 5322)

| Kind | Examples | Expected |
|---|---|---|
| Valid | `user@example.com`, `first.last@sub.example.co.uk`, `user+tag@example.com` | Accepted |
| Invalid | `plainaddress`, `@no-local.com`, `user@`, `user@@example.com`, `user@.com` | Refused |
| Valid, and often refused on purpose | `"test"@example.org`, old forms with spaces around the dot | **A question.** Assert neither |

`user+tag@` refused is a frequent defect. Upper and lower case: does the product see one account or two? A question.

## HTTP status (RFC 9110, and 6585 for 429)

| Case | Usual status |
|---|---|
| Not authenticated | 401 |
| Authenticated, not allowed | 403, or 404 when the existence must stay hidden |
| Not found | 404 |
| Malformed request | 400 |
| Already exists, or lost a race | 409 |
| Well formed, breaks a rule | 422, or 400 in many APIs |
| Too many requests | 429 |

The description of the API wins. When it is silent, test that the request is refused and that nothing changed, and ask for the code.

## Currencies (ISO 4217)

`EUR` and `USD` have two decimals, `JPY` none, `BHD` three: test the rounding of each kind that the product accepts. `EURO`, `EU` and `US$` are not codes.
`XXX` is a registered code that means "no currency". A list of codes accepts it, a payment should not: ask what the field means.

## Countries (ISO 3166)

`FR`, `US`, `JP`, and in three letters `FRA`, `USA`. `GB` is the code, `UK` is only reserved. `XA` to `XZ` are left to users, and some systems use `XK` for Kosovo.
Does the field accept assigned codes only? A question.

## Bank accounts (IBAN, ISO 13616)

`FR14 2004 1010 0505 0001 3M02 606` is valid: the remainder by 97 is 1, and France has 27 characters. Change one digit, or swap two different neighbours, and it must be refused. A wrong length with a correct
remainder must be refused too. Spaces and lower case: accepted and cleaned, or refused? A question.

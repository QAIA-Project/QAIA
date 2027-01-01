# Kinds of weakness: proof and repair

## Someone else's objects

Proof: account B asks for an object of A, by reading, changing, deleting, exporting, and through lists, filters and nested objects. Repair: the
condition on the organisation inside the query itself, `findOne({ _id: id, orgId: user.orgId })`, one place for the rule, 404 for both cases.
An administrator is administrator **of something**: test one of company A on company B.

## Fields that must not be set

Proof: on your own test account, add `"role": "admin"` to a normal update, and read it back. Repair: list of allowed fields.

## Injection

- SQL: parameters, never text joined. An ORM protects until raw text is used.
- Document databases: `?name[$ne]=x` becomes an object in many frameworks. Repair: check that the type is text.
- Path: `name=../other/file`. Repair: resolve the full path, then check that it is still under the folder; better, an identifier and not a name.
- Page: show `<b>x</b>` as text. Repair: escaping by the framework, content policy.
- Address to fetch: internal addresses, redirections. Repair: list of allowed hosts, check after resolution.

## Passwords, tokens, reset

Passwords: Argon2id, scrypt or bcrypt. Token: at least 128 random bits from a generator made for it, kept as a hash, one use, short life
(an hour or less), older ones cancelled. The link uses an address from the configuration. After a reset: end all sessions, tell the owner. Same answer,
and about the same delay, whether the account exists or not. Limit of requests for each account and each address.

## Sessions

Proof of a real logout: keep the cookie, log out, use it again. Expected: refused. The same after a password change, and after a right is removed. A
self-contained token stays valid until its end unless the server keeps a list or a version number for each user. Repair: short life with renewal, and a
version checked by the server.

## Another site acting or reading for the user

| Setting | Effect |
|---|---|
| Origin of the caller reflected, with credentials allowed | Any site **reads** the answers as the user. Repair: fixed list |
| Cookie `SameSite=None` | Sent from every site. `Lax` stops it except for a top-level visit by GET |
| Server accepts `text/plain` or form bodies | Another site can **send** without a preliminary request, even if it cannot read |
| Action on GET | A link or a picture is enough |

Proof: a page on another origin that you host, with your own test account, reading your own name. Then a harmless change. Repair: `SameSite=Lax` or `Strict`,
check of `Origin`, token against forgery, strict body type.

## Limits on login

Only for each address: an attacker uses thousands, and an office behind one address is blocked. Only for each account: anyone can lock a victim, and one common password is tried on all
accounts. Use both, with a growing delay, and watch the total. Count on shared storage if there are several servers. A limit must also
cover reset, codes received by message and the API of the mobile application.

## Uploads

Name chosen by the server, type checked by content, size limited, stored outside the served folder, sent with `Content-Disposition: attachment` and
`nosniff`, access checked at download. Pictures in SVG can contain script.

## Severity

Who can do it (anyone, a customer, an administrator), on whose data, how many, and is it seen? Anyone to everyone's data is critical.

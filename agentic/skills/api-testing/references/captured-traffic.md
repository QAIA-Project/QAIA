# From recorded traffic to checks

Use this page when the user gives a HAR file or another export of HTTP calls. You read a file that exists. Do not capture traffic, do not replay it.

## Mask first, before you write or quote anything

| What | Where |
|---|---|
| Credentials | `Authorization`, any header about keys, tokens or secrets, `Cookie` and `Set-Cookie` whole |
| Secret values | Parameters and fields named token, key, secret, session, auth, code, signature, password, in addresses and bodies. Keep the name |
| Personal data, **everywhere** | E-mails, phones, names, card numbers (13 to 19 digits with a right check digit): in paths, parameters, headers such as `Location` and `Referer`, and bodies |

Give the kinds and the counts, never a table from original to replacement. Names in free text and national numbers can escape: say so, and ask for a cleaned file if there may be some.

## Group

Method, path, and the **names** of the parameters. `GET /tasks` and `GET /tasks?status=` are two groups. A masked part of a path stays masked here: `/users/[e-mail]/orders`. `/tasks/1` and `/tasks/2` are probably one route: write it as a supposition, the file does not say it.

## What each group gives

- **Codes seen**, all of them, with the counts: "200 three times, 500 once". The rare one is often the interesting one.
- **Shape of the answer**: names and types of the fields, never the values.
- **Headers that matter**: type, cache, security. Absent here means absent in this recording.
- **Time**: one measure, not a target. Limits of time belong to a load test.
- **Number of samples.** One sample shows what happened once.

## What it does not give

It shows what the service **did**, not what it must do. A recorded error can be the bug. Before one of these becomes a test, someone says that the behaviour is right, or a rule does. A route that is absent
is not covered, and is not useless either.

## Output

One line per group: method, path, samples, codes, shape, headers, time. Then what deserves a test and why, what contradicts the description, the questions, and the count of masked values.

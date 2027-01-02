# From an OpenAPI file to tests, and back

Use this page when you have an OpenAPI, Swagger or JSON Schema file, to derive the tests or to compare it with a suite that exists.

The file says what the API **promises**, not what it does. It is often late. Write "the description promises X".

## First, is there enough to work with?

1. Follow each `$ref` inside the document. A schema that is still a `$ref` looks as if it had no constraint, and all its refusals are lost without a sign. Do not download a remote
   reference: list it as not read.
2. Count the operations, those that write, the documented 4xx and 5xx, and the security declared.
3. Do not copy example credentials, keys or internal addresses from the file into tests or reports. Use variables.
4. No error documented anywhere, or operations that write and no security anywhere: say it **before** the results. A short list of tests must not look like a well covered API.

## What each element gives

| In the file | Tests |
|---|---|
| `responses` | One per code declared, errors included |
| `security`, on the operation or inherited from the top | Nothing sent, wrong credential, missing scope. `security: []` on an operation, or `{}` in the list, means that anonymous calls are allowed |
| `required` | Each field left out of the request, one at a time, the rest valid. Not those marked `readOnly`: they are required in the **answer** only. `writeOnly` is the reverse |
| `enum` | Each value, and one outside |
| `minLength`, `maximum`, `minItems`... | At the limit, and one step outside |
| `exclusiveMinimum` | Version 3.0: `true` beside `minimum`. Version 3.1: the number itself. In both, the limit is refused |
| `null` | Version 3.0: `nullable: true`. Version 3.1: `null` among the types, `nullable` has no effect. Null and absent are two cases |
| `pattern`, `format` | One that conforms, one that does not. For dates and e-mails, use the published standard |
| `additionalProperties: false` | One unknown field |
| The protocol, never described | Another method on the path, another or no content type, empty body, body too large, a write on the whole collection (`DELETE /bookings`), quota passed. Codes not described are questions |
| `description`, `default` | **Not a test.** A sentence for people, and a value that the server may not apply: questions |

Quote the element in each test (`createBooking, responses.409`), not only the operation: whoever reads a failure sees which promise is broken.

## Contradictions to look for each time

1. A required parameter with a default: one of the two is useless.
2. The same field limited in one place and free in another.
3. Security declared, and no 401 or 403 described.
4. A limit written in the text and absent from the schema.

Each is a question. Do not choose.

## A refusal without a code

Test the refusal and leave the code open: "4xx, and nothing was created". For a missing credential, a redirect to the login page also counts, read **without following it**, because the login page
answers 200. A 5xx is never a refusal. Everything else in the request is valid, otherwise a 400 on the body passes for an access control that does not exist.

## Three traps seen on a real server

- **A partial update proved with a field that was there.** The test changed `name` and checked `name`. The server had answered `{"item": {"name": "old"}, "name": "new"}`: green, with the object destroyed.
  Send a field that the object did not have, and check that a field you did not send kept its place and its value.
- **A field that belongs to the server, sent with another type.** `{"id": 3}` was stored as a number, and `GET /posts/3` then answered 404. That the generated `id` is a string proves nothing here.
- **Filters that work alone and not together.** "More than 150" and "less than 300" each gave the right list. Both together returned everything. Try the pairs on the same field.

## Calls that only make sense in a row

Created, then found. Deleted, then no longer readable, and a second delete. Created by one person, then read, changed and deleted by another. Keep one action per test: the calls before it prepare the
state, the calls after it check the effect.

## Compare the file with an existing suite

Two documents, nothing to run. Look for:

- a code that the suite checks or simulates and the file never declares;
- an error that the file promises and no test mentions. A missing 200 is not a finding: an ordinary test does not write it;
- a path that the suite calls and the file does not describe. Remove the base path of `servers` first. `4XX` covers its hundred, `default` covers the rest.

Open the line before you report it. Say how many pairs of path and code you could read in the suite: three out of two hundred tests is not an agreement. Each difference is a question for those who own the
contract: the file, the suite or a change in progress may be wrong.

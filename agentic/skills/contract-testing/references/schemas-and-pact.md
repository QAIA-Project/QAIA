# Schemas, events and Pact

## Avro and compatibility modes

Reading uses two schemas: the writer's and the reader's.

- A field the reader wants and the writer did not write: the reader's **default** is used. No default, error.
- A field the writer wrote and the reader does not know: ignored.
- Types widen in one direction only: a `long` reader accepts a written `int`. An `int` reader fails on a written `long`.
- An **alias** belongs to the reader: it lets a **new** reader find the old name. It does nothing for an old reader.
- A new enum symbol fails in an old reader, unless its enum has a default.

| Mode | Guarantees | Deploy first |
|---|---|---|
| BACKWARD | The new schema reads the data of the previous one | Readers |
| FORWARD | The previous schema reads the new data | Writers |
| FULL | Both | Any |
| `_TRANSITIVE` | The same with **all** earlier versions | Same |

Modes without TRANSITIVE compare with the last version only. That is too little when messages live long or someone reads the topic again
from the beginning. To add: with a default. To remove: only what has a default in the version still being read.

Method for a list of changes: one column for each reader (its version, and whether it reads old messages), one line for each change, then the
mode's opinion, then the order of deployment that the mode supposes. Check that this order is possible with the real calendars.

## Protobuf

The number is the contract, the name is not (except in JSON). Never reuse a number: `reserved`. Changing type is rarely safe. An absent field
reads as the default: absent and zero look the same without `optional`.

## Events

Beyond the shape: the key (decides order), duplicates, order between types, a message that can never be processed (where does it go, who
is told), and consumers that start again from the beginning.

## Pact with several versions alive

- The pact says what **one version of one consumer** needs. It covers only what its tests exercise.
- The provider must verify the pacts of the versions **in production and in release**, plus the main branch. Verifying only the latest one tests
  the future and forgets the present.
- Record each deployment or release of a version in an environment. Before deploying, ask whether this version is compatible with
  what is in that environment (`can-i-deploy`).
- Mobile: several released versions stay alive. Mark them as released and supported until you retire them.
- Exact matching on values makes contracts break for nothing. Match on type, and on value only where the value matters.
- A pact is not a functional test of the provider.

## Expand, migrate, contract

1. Write both, read the old. 2. Move readers one at a time. 3. Measure use of the old: logs, versions in use. 4. Set a date with the last ones.
5. Remove. Each step can be undone alone.

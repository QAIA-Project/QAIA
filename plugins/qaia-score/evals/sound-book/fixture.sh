#!/usr/bin/env bash
# Writes the files the case is about into the empty workspace of the run.
set -eu
cat > story.md <<'STORY'
# Collect a parcel from a locker

As a customer, I want to open the locker with my pickup code, so that I collect my parcel without staff.

- AC1: the right code opens the locker and the parcel is recorded as collected.
- AC2: a wrong code leaves the locker closed and shows "Unknown code".
- AC3: after 3 wrong codes in a row, the terminal refuses any code for 10 minutes and shows "Too many attempts".
- AC4: a code expires 7 days (168 hours) after it is issued; an expired code leaves the locker closed and shows "Code expired".
STORY
mkdir -p tests
cat > tests/parcel_locker.feature <<'BOOK'
Feature: Collect a parcel from a locker

  Background:
    Given parcel "P-100" is in locker 12 with pickup code "482913" issued on 2026-03-01 at 10:00

  # AC1
  Scenario: The right code opens the locker
    Given the time is 2026-03-02 09:00
    When the customer enters the code "482913"
    Then locker 12 is open
    And parcel "P-100" has the status "collected"

  # AC2
  Scenario: A wrong code leaves the locker closed
    Given the time is 2026-03-02 09:00
    When the customer enters the code "000000"
    Then locker 12 is closed
    And the message "Unknown code" is displayed

  # AC3
  Scenario: The third wrong code in a row blocks the terminal
    Given the customer has entered 2 wrong codes in a row at 2026-03-02 09:00
    When the customer enters the code "000000" at 2026-03-02 09:01
    Then locker 12 is closed
    And the message "Too many attempts" is displayed

  # AC3
  Scenario Outline: The right code during and after the block
    Given the terminal was blocked at 2026-03-02 09:01
    When the customer enters the code "482913" at <time>
    Then locker 12 is <state>

    Examples:
      | time             | state  |
      | 2026-03-02 09:10 | closed |
      | 2026-03-02 09:12 | open   |

  # AC4
  Scenario Outline: The code around its expiry
    Given the time is <time>
    When the customer enters the code "482913"
    Then locker 12 is <state>

    Examples:
      | time             | state  |
      | 2026-03-08 09:59 | open   |
      | 2026-03-08 10:01 | closed |

  # AC4
  Scenario: An expired code is explained to the customer
    Given the time is 2026-03-09 10:00
    When the customer enters the code "482913"
    Then locker 12 is closed
    And the message "Code expired" is displayed
BOOK

# Feature: US-SITE-001 — what the pages show, on a phone and without a mouse
# Level e2e (ADR 0008): a width, a focus order and a rendered excerpt only exist on the screen.
# Derived from 01-extraction.md AC4/AC8 and 03-design.md conditions C15-C17.
Feature: The pages stay readable on a phone and quote their sources exactly

  Background:
    Given the site is served locally as the Pages workflow publishes it

  # C15 — red first: the home page was 581 px wide, and the header hid its first row of links
  @QAIA-US-SITE-001-015 @AC8 @P1 @e2e @ep
  Scenario Outline: Every page fits a phone screen
    Given a visitor opens "<page>" on a screen 375 px wide
    When the page has finished rendering
    Then its content is at most 375 px wide
    And 0 navigation links of its header are outside the screen

    Examples:
      | page              |
      | /                 |
      | /compare.html     |
      | /walkthrough.html |
      | /try.html         |
      | /demo/            |

  # C16 — red first: code blocks out of keyboard reach, no main landmark, a skipped heading level
  @QAIA-US-SITE-001-016 @AC8 @P2 @e2e @ep
  Scenario Outline: No page carries a serious accessibility finding
    Given a visitor opens "<page>" on a screen <width> px wide
    When axe-core analyses the page
    Then it reports 0 findings of serious or critical impact
    And it reports 0 findings about the main landmark or the heading order

    Examples:
      | page              | width |
      | /                 | 375   |
      | /                 | 1280  |
      | /compare.html     | 375   |
      | /compare.html     | 1280  |
      | /walkthrough.html | 375   |
      | /walkthrough.html | 1280  |
      | /try.html         | 375   |
      | /try.html         | 1280  |
      | /demo/            | 375   |
      | /demo/            | 1280  |

  # C17 — red first: an expected result had been added to a scenario announced as verbatim
  @QAIA-US-SITE-001-017 @AC4 @P1 @e2e @ep
  Scenario Outline: Every excerpt is identical to the file it quotes
    # contract: AC4 -- line breaks may differ, and "[...]" marks a cut
    Given a visitor opens "<page>"
    When they compare each excerpt with the file it names
    Then 0 excerpts differ from their source

    Examples:
      | page              |
      | /                 |
      | /walkthrough.html |

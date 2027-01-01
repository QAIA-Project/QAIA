# Criteria and patterns

## Criteria most often involved

| Number | Name | Level | In practice |
|---|---|---|---|
| 1.1.1 | Non-text Content | A | Useful picture described, decorative one empty |
| 1.3.1 | Info and Relationships | A | Label, heading, table, group said by the code |
| 1.4.1 | Use of Color | A | Not by colour alone |
| 1.4.3 | Contrast (Minimum) | AA | 4.5 to 1. Large text (24 px, or 18.66 px bold) 3 to 1. Disabled controls and logos excepted |
| 1.4.10 | Reflow | AA | 320 px wide without scrolling both ways |
| 1.4.11 | Non-text Contrast | AA | 3 to 1 for control edges, icons, focus |
| 2.1.1 | Keyboard | A | Everything by keyboard |
| 2.1.2 | No Keyboard Trap | A | One can leave |
| 2.2.1 | Timing Adjustable | A | Warn at least 20 seconds before, easy to extend (not if the limit is over 20 hours) |
| 2.4.3 | Focus Order | A | Order has a meaning |
| 2.4.7 | Focus Visible | AA | One sees where one is |
| 2.5.3 | Label in Name | A | The spoken name contains the visible words |
| 3.3.1, 3.3.2 | Error Identification, Labels | A | Error in words, next to the field and linked |
| 4.1.2 | Name, Role, Value | A | Home-made controls say what they are and their state |
| 4.1.3 | Status Messages | AA | Announced without moving focus |

## Added in WCAG 2.2

| Number | Name | Level | In practice |
|---|---|---|---|
| 2.4.11 | Focus Not Obscured (Minimum) | AA | The focused element is not **entirely** hidden by content such as a fixed header |
| 2.4.12 | Focus Not Obscured (Enhanced) | AAA | Not hidden at all |
| 2.4.13 | Focus Appearance | AAA | Size and contrast of the focus mark |
| 2.5.7 | Dragging Movements | AA | Another way with simple clicks. A keyboard way does not replace it |
| 2.5.8 | Target Size (Minimum) | AA | 24 by 24 CSS px, or enough space around. Links within a sentence excepted |
| 3.2.6 | Consistent Help | A | Help in the same relative order on each page that has it |
| 3.3.7 | Redundant Entry | A | Do not ask twice for the same thing in one process |
| 3.3.8 | Accessible Authentication (Minimum) | AA | No test of memory, copying or puzzle without another way or help. Allow paste and password managers |

Removed in 2.2: 4.1.1 Parsing.

## Contrast

For each channel c = value / 255; if c is at most 0.04045 then c / 12.92, else ((c + 0.055) / 1.055)^2.4. L = 0.2126 R + 0.7152 G + 0.0722 B.
Ratio = (lighter + 0.05) / (darker + 0.05). On white: #767676 gives 4.54 (passes), #777777 gives 4.48 (fails), #999999 gives 2.85, #949494 gives 3.03.

## Patterns

**Modal.** `role="dialog"`, `aria-modal`, name from its title. Focus goes in, stays in, Escape closes, focus returns to the opener. The rest is inert.
The `dialog` element with `showModal()` does most of it.

**Combobox.** The field keeps focus. `role="combobox"`, `aria-expanded`, `aria-controls` to the list. Arrows move `aria-activedescendant`, the option has an
`id` and `aria-selected`. Enter chooses, Escape closes. Number of results announced. Choosing with the mouse on `mousedown` is normal: the field
loses focus before `click`.

**Tabs.** `tablist`, `tab`, `tabpanel`. Arrows between tabs, Tab enters the panel.

**Menu of links.** A button with `aria-expanded` and a list of links. `role="menu"` is for application menus and needs arrow keys.

**Toast.** Live region present in the page before the message. Long enough to read, or kept somewhere. An action in a toast that disappears is
out of reach for many.

**Form.** Visible label, error in words linked to its field, focus to the first error or to a summary. Nothing sent on change of a choice.

**Table.** `th` with `scope`. Sort announced by `aria-sort`.

**Endless list.** What follows it cannot be reached by keyboard. Offer a "more" button.

## What only a person can tell

Whether the names make sense, the order is logical, the announcements are too many, and the journey is bearable with a screen reader.

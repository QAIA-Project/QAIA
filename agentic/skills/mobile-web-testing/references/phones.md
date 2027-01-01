# Phones in detail

## What each means can prove

| Means | Proves | Does not prove |
|---|---|---|
| Narrow window | Layout at a width | Touch, bars, keyboard, engine |
| Chromium with a phone profile | Size, touch events, pixel density, user agent | Anything about Safari |
| WebKit of Playwright | Much of the engine's layout and script | Bars, keyboard, pop-up blocking, pages put to sleep, payment, camera of iOS |
| iOS simulator | Real Safari, keyboard, bars | Speed, camera, real network, some payments |
| Real device | All of it, for this model and version | The others |

## iOS Safari

- Pages in the background are stopped, and sometimes reloaded on return. Keep what was typed.
- Back shows the page from memory (`pageshow` with `persisted`): old basket, button still disabled.
- Storage written by script can be removed after seven days without a visit.
- Dates: parse only full ISO forms. An invalid date gives `Invalid Date` without an error: always check it.
- Smart punctuation replaces quotes and double hyphens.
- Photos are HEIC on the phone, often converted to JPEG when uploaded, with the rotation in the metadata.

## Android

- Many versions of the system, one recent browser engine. Samsung Internet has its own dark mode and content blockers.
- The page may be killed while the camera or the file chooser is open: the form comes back empty.
- The system's back button must close the modal, not leave the site.
- Font size of the system can be large.

## Browsers inside applications

Separate cookies: not logged in, empty basket. Downloads, file choice, pop-ups and payment wallets often missing. A login provider may refuse. After a bank
application, the return opens the default browser, without the session. Test: open the link **from** the application. Offer "open in the browser".

## Leaving and coming back: payment and login

1. Normal return. 2. Return by the back button. 3. Return in another browser. 4. No return, and the payment is done: does the order follow by itself?
5. Return after expiry. 6. Twice. The server must know the result without the page.

## Photos

Camera refused, then allowed in the settings. 12 to 48 million pixels on a slow network: progress, interruption, retry. Portrait shown upright. Limit of
size said before the upload.

## Keyboard

Right keyboard for each field, next field key, the field and its error visible while typing, the main button reachable, automatic filling of address, card
and received code (`autocomplete="one-time-code"`).

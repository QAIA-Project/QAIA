# iOS and Android

## Permissions

| | iOS | Android |
|---|---|---|
| Asked | Once. Then only the settings | Twice, then refused for good |
| Location | Once, while using, always; exact or approximate | The same, "always" in the settings only; exact or approximate |
| Notifications | Asked | Asked since Android 13. Before, allowed at installation |
| Photos | Selected ones only is possible | Selected ones since Android 14 |
| Removed later | The app is stopped | The app is stopped; also automatic removal when unused |

For each: accepted, refused, refused for good, limited, removed while the app waits. The app explains, goes on without, and gives the way to the settings.

## Background

iOS gives a few seconds, then suspends; regular work is not guaranteed. Android delays work when the phone sleeps, and some makers kill
applications: a permanent notification is needed for continuous work. Test: screen off for an hour, battery saver, application swiped away.

To provoke: Android `adb shell am kill <app>` (in the background), "Don't keep activities", `adb shell dumpsys deviceidle force-idle`. iOS: open heavy apps, or stop from the debugger.

## Clock

A delay measured with the wall clock can be fooled by changing the time. Test: change the time in both directions while in the background.

## Biometrics

Match, no match, too many failures (system lock), not enrolled, removed, **a new finger or face added**: sensitive keys should then need the password again. A
simulator gives only "match" or "no match". Fallback code always possible.

## Push

Application open, in the background, killed. Tap opens the right screen, also when logged out. Content hidden on a locked screen if sensitive. New token after
reinstallation. Two devices.

## Links

Installed or not, logged in or not, application already open on another screen, old link.

## Web view inside the app

No network, error page, back gesture, outside links, keyboard over a field, session shared or not with the app, file and camera access, return from a bank
application.

## Simulator or emulator, or device

| Not reliable without a device | Reason |
|---|---|
| Camera, scanning | iOS simulator has no camera. Android emulator shows a false scene |
| Speed, heat, battery | Another processor |
| Real push delivery, makers' restrictions | Absent or partial |
| Contactless, Bluetooth, some payments | Absent |

## A Maestro flow

```yaml
appId: com.example.app
---
- launchApp:
    clearState: true
    permissions: { notifications: deny }
- tapOn: { id: "login_email" }          # TO CONFIRM
- inputText: "buyer-${RUN_ID}@example.test"
- tapOn: { id: "login_submit" }
- extendedWaitUntil:
    visible: { id: "home_balance" }
    timeout: 15000
- assertVisible: { id: "home_balance" }
```

Run on two sizes and two languages before you trust it. Keep one journey for each file, and common steps in a file called by `runFlow`.

## Devices to choose

From real use: the oldest system supported, the most used, the newest. One small screen, one large. On Android two makers at least.

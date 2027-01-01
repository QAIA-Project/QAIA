---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Write the Playwright test. After a user uploads a new profile picture (processed in the background, 2 to 20 seconds), the picture changes in the header, also in a second tab that is already open, without a reload. The upload button is an icon without a name, the header picture is `<img class="css-1x9f">` without alt text. We cannot run anything here.

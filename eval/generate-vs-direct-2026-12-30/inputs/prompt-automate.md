Run the QAIA `automate` skill on the test book in /tmp/tp/run/project/.qaia/testbooks/. The skill is at /tmp/tp/plugin-playwright/skills/automate/SKILL.md: read it, then follow its steps in order, reading each page it tells you to read. Use /tmp/tp/run/project as the project root; the suite goes in /tmp/tp/run/project/tests-e2e/.

The running application is http://127.0.0.1:4601/backbone/ (the implementation its authors name as their reference). It is a third party's application: never modify it. The requirement is /tmp/tp/run/requirement.md.

Constraints of this environment:
- Playwright and Chromium are already installed: `require('playwright')` and `@playwright/test`, if present, resolve from any directory. Do not run `playwright install`. If `@playwright/test` does not resolve, `npm install` it at the version of the installed `playwright`, in the project root. If Chromium is not found, use executablePath /opt/pw-browsers/chromium. Pass `--trace off`.
- Desktop Chromium only; no mobile project, no other engine.
- The suite will later be run unchanged against other implementations of the same requirement: read the application address from the environment variable APP_URL (default: the address above), and do not hard-code anything the requirement leaves to each implementation (for example the localStorage key name).
- No human is available. Where the skill says to stop for the user's call, record the point in the report and go on with the rest.
- A failing test that shows the application departing from the requirement stays failing: do not soften it. A failing test caused by your own code is yours to fix.
- Do not open the application's source files on disk, nor anything under /tmp/tp other than the paths named here. Do not search the web, do not start sub-agents, do not use any other skill.

Finish with a reply under 120 words: tests written, passed, failed, blocked, P1 executable over P1 total, and each failure in one line. Do not evaluate your own work.

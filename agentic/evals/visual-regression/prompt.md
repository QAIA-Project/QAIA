---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Our visual suite passes, yet last week the checkout button was invisible in production on 360 px wide phones in dark mode. Config: one baseline per page at 1280x720, light theme, maxDiffPixelRatio 0.05, full-page screenshots, the footer and header masked with one mask covering the top and bottom 200 px. Why did it not catch it, and what do you change?

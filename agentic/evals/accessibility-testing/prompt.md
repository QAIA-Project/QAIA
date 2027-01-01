---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Review against WCAG 2.2 AA.
```html
<label for="q">Search</label><input id="q" type="search">
<button aria-label="Submit">Find products</button>
<img src="divider.png" alt="">
<a href="/terms" style="color:#0000ee">Terms</a>
<input type="password" id="pw" onpaste="return false" aria-label="Password">
<div role="status"></div>
<button style="width:16px;height:16px;margin:0" aria-label="Close">x</button><button style="width:16px;height:16px;margin:0" aria-label="Help">?</button>
```

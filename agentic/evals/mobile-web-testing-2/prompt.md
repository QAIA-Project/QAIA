---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Before we call our site "mobile ready": what breaks on phones here, and which points can we only check on a real device?
```html
<meta name="viewport" content="width=device-width, initial-scale=1, user-scalable=no">
<style> .app{height:100vh} .pay{position:fixed;bottom:0} .menu:hover ul{display:block} </style>
<input type="number" name="cardCode" maxlength="4">
<script>
 ticket.onclick = async () => { const r = await fetch('/ticket'); window.open((await r.json()).url) }
</script>
```

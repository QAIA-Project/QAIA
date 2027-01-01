---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Review this city field for WCAG 2.2 AA. Only real problems, please: the team is tired of false alarms.
```jsx
<label>City</label>
<input role="combobox" aria-expanded={open} value={q}
       onChange={e => { setQ(e.target.value); setOpen(true) }} onBlur={() => setOpen(false)} />
{open && <ul role="listbox">
  {items.map(i => <li role="option" key={i} onMouseDown={() => pick(i)}>{i}</li>)}
</ul>}
{err && <p style={{ color: '#cc0000', background: '#fff' }}>{err}</p>}
```

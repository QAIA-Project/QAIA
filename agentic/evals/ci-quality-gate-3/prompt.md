---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

This target has been green for weeks, in CI too. EXCLUDES was edited last month. In which ways can it be green without having checked anything? Propose the fix and how we make sure it does not come back.
```make
lint:
	@if find . -name '*.feature' $(EXCLUDES) | grep -q . ; then \
	  find . -name '*.feature' $(EXCLUDES) | xargs ./node_modules/.bin/gherkin-lint ; \
	else echo "nothing to check" ; fi

check: lint
	python tools/check_links.py
	-python tools/check_ids.py
	@cd bridge; npm test
```

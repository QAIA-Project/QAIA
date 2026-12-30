# Techniques often misapplied

- **Domain testing** (CTAL-TA v4.0 §3.1.1) — for several related variables whose bounds combine,
  such as a shipping price driven by weight *and* distance. One variable alone is boundary analysis.
- **State transition** (§3.2.2) — list every state against every event, mark each cell valid or
  forbidden, *then* derive. Prose only mentions the transitions someone thought of.
- **Scenario-based** (§3.2.3) — one journey per story, tagged `@smoke`, one outcome, excluded from
  atomicity counting. It re-verifies nothing covered elsewhere.
- **CRUD** (§3.2.1) — when the lifecycle drives the scenario, not a change of a single status field.
- **Metamorphic** (§3.3.2) — when the exact result depends on something unsourced (a rate, a score):
  assert the relation instead. Doubling the input doubles the total; the same input gives the same
  class; reordering changes nothing. Better than an invented figure.
- **AI feature** (CT-AI v2.0) — the application's own model: malformed input degrades gracefully,
  repeated input stays within the stated tolerance, plus the relations above. Drift monitoring is a
  gap to raise, not an assertion.

Partitioning, boundary analysis and error guessing are Foundation Level techniques, which CTAL-TA
does not reclassify. Considered and excluded: random testing (§3.1.3), test charters and
session-based testing (§3.4.1), crowd testing (§3.4.3).

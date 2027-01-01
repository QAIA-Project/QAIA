---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

After merging "retry failed mails" this test is red in 3 runs out of 10: `expect(mailbox.messages).toHaveLength(1)` receives 2. The developer says: "With retries two mails are normal, change the test to accept 1 or 2."
Diff: the queue consumer now has `visibilityTimeout: 5s, maxReceive: 3`; it sends the mail, then deletes the message from the queue.
Log of a red run: `10:00:00.1 received m1` `10:00:05.1 received m1` `10:00:05.3 mail sent` `10:00:05.9 mail sent`
Log of a green run: `10:02:00.1 received m1` `10:02:01.0 mail sent` `10:02:01.1 deleted m1`

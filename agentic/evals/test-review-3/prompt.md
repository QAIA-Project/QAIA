---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Review before merge. Rules: R1 a voucher of 5 EUR applies from 30 EUR of goods. R2 one voucher per order. R3 a refused voucher leaves the total unchanged.
```ts
test.beforeEach(async ({ api }) => { order = await api.createOrder() })   // new customer and order each time
test('R1 applies above the minimum', async ({ api }) => {
  await api.addItem(order, { price: 3100 })
  const r = await api.applyVoucher(order, 'WELCOME5')
  expect(r.status()).toBe(200)
  expect((await api.getOrder(order)).total).toBe(2600) })
test('R1 R3 refused below the minimum', async ({ api }) => {
  await api.addItem(order, { price: 2999 })
  const r = await api.applyVoucher(order, 'WELCOME5')
  expect(r.status()).toBe(422)
  expect((await api.getOrder(order)).total).toBe(2999) })
test('R2 R3 second voucher refused', async ({ api }) => {
  await api.addItem(order, { price: 5000 })
  await api.applyVoucher(order, 'WELCOME5')
  const r = await api.applyVoucher(order, 'SPRING5')
  expect(r.status()).toBe(422)
  expect((await api.getOrder(order)).total).toBe(4500) })
```

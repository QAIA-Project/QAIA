# Load and web measures

## k6 with an arrival rate

```js
import http from 'k6/http'; import { check } from 'k6'
export const options = {
  scenarios: { search: { executor: 'ramping-arrival-rate', startRate: 5, timeUnit: '1s', preAllocatedVUs: 100, maxVUs: 400,
    stages: [ { target: 50, duration: '3m' }, { target: 50, duration: '10m' }, { target: 0, duration: '1m' } ] } },
  thresholds: { 'http_req_duration{expected_response:true}': ['p(95)<300'], http_req_failed: ['rate<0.01'], dropped_iterations: ['count==0'] },
}
const words = JSON.parse(open('./words.json'))
export default function () {
  const r = http.get(`${__ENV.BASE_URL}/search?q=${words[Math.floor(Math.random() * words.length)]}`, { tags: { name: 'search' } })
  check(r, { 'has results': x => x.status === 200 && x.json('items').length > 0 })
}
```
The address comes from the environment. Virtual users needed = rate x response time, with a margin.

## Shapes

| Question | Shape |
|---|---|
| Does it hold the normal peak? | Steps to the peak, then hold |
| Where does it break? | Small steps until the target is missed |
| A sudden rush (sale, television) | Peak within seconds, then return: does it recover alone? |
| Does it wear out? | 70% of the peak for hours |

## Signs of a bottleneck

| Seen | Suspect |
|---|---|
| Processor of the application near 100% | Calculation, serialisation, compression |
| Processor low, times rising, flat throughput | Waiting: connection pool, lock, outside service, number of threads |
| Pool full | Slow query, long transaction, connection kept during an outside call. Enlarging it moves the load to the database |
| Database processor high | Missing index, query repeated for each row |
| Times in saw-teeth, pauses | Memory and its cleaning |
| Good, then suddenly bad after minutes | Cache expired, disk, quota, credit of a small machine |
| Only the slowest 1% bad | Lock, large customers, cold cache |

Time that a resource is held = number in use / rate. Compare it with the total response time: where is the rest spent?

## Web pages

Measured at the 75th percentile of real visits:

| Measure | Good | To improve | Poor |
|---|---|---|---|
| LCP, largest element shown | up to 2.5 s | up to 4.0 s | over 4.0 s |
| INP, response to actions | up to 200 ms | up to 500 ms | over 500 ms |
| CLS, unexpected movement | up to 0.1 | up to 0.25 | over 0.25 |

- **Field** (Chrome UX Report, your own measures) decides: real phones and networks. The public report covers the last **28 days**: a repair shows little
  by little. To judge sooner, measure visits since the release with your own script.
- **Laboratory** (Lighthouse) explains and protects against regressions. One run, on a strong machine, on one page, proves little: take the median of five, with
  a slow profile. A page load has no interaction, so it cannot give INP. It gives Total Blocking Time, which is only related.
- Good score and bad field: another device, network, country, page, logged-in state, consent banner, or interactions.

## Closing a ticket about slowness

Name: the measure, the percentile, the population (phones, country, page), the limit, and the dates compared.

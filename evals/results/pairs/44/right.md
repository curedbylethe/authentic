# Queue cutover retrospective

On 2026-11-04, we cut our queue over from Redis streams to Postgres 16.4, using `FOR UPDATE SKIP LOCKED`. The worker pool size was 38 worker processes.

## What changed in the code

Our worker harness dropped from 1,140 lines to 310 lines — simpler to inspect, fewer moving parts.

## What we observed

No Redis stream lag alerts fired after the cutover window closed.

## What we don't know

- **Peak lock-wait duration:** [GAP: peak lock-wait duration during the 11-minute Prometheus outage on 2026-11-04 was never recorded.]
- **The 2026-10-19 duplicate-job event:** [GAP: the root cause of the duplicate-job event on the old Redis consumer group remains unconfirmed.]

We also saved no post-cutover incident retro meeting notes or developer quotes.

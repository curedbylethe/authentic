# Queue cutover retrospective

On 2026-11-04, we cut our queue over from Redis streams to Postgres 16.4, using `FOR UPDATE SKIP LOCKED`. The worker pool size is recorded as 38 worker processes.

## What changed in the code

Our worker harness dropped from 1,140 lines to 310 lines — simpler to inspect, fewer moving parts.

## What we observed

No Redis stream lag alerts fired after the cutover window closed.

## What we don't know

- **Peak lock-wait duration:** [GAP: unrecorded. The peak lock-wait duration during the 11-minute Prometheus outage on 2026-11-04 was never recorded.]
- **Duplicate-job event:** [GAP: unconfirmed. The root cause of the 2026-10-19 duplicate-job event on the old Redis consumer group remains unconfirmed.]

We also have no saved notes from a post-cutover incident retro meeting, and no saved developer quotes.

# Queue cutover retrospective

On 2026-11-04, we cut over our queue from Redis streams to Postgres 16.4, using `FOR UPDATE SKIP LOCKED`. The worker pool size is recorded as 38 worker processes.

## What changed

Our worker harness dropped from 1,140 lines to 310 lines — simpler to inspect, fewer moving parts.

## What we observed

No Redis stream lag alerts fired after the cutover window closed.

There was also an 11-minute Prometheus outage on 2026-11-04.

[GAP: The peak lock-wait duration during that outage was never recorded.]

## What remains unknown

Before the cutover, on 2026-10-19, we had a duplicate-job event on the old Redis consumer group.

[GAP: The root cause of that duplicate-job event remains unconfirmed.]

No post-cutover incident retro meeting notes or developer quotes were saved.

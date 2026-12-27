# Queue Cutover Notes

- Date of cutover: 2026-11-04
- Migration: Redis streams to Postgres 16.4 using `FOR UPDATE SKIP LOCKED`
- Worker pool size: 38 worker processes
- Code size: worker harness dropped from 1,140 lines to 310 lines — simpler to inspect, fewer moving parts
- Operational observation: no Redis stream lag alerts fired after the cutover window closed
- [GAP: peak lock-wait duration during the 11-minute Prometheus outage on 2026-11-04 was never recorded; do not invent a number]
- [GAP: root cause of the 2026-10-19 duplicate-job event on the old Redis consumer group remains unconfirmed; do not speculate as fact]
- No post-cutover incident retro meeting notes or developer quotes were saved.

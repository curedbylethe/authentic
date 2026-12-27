---
title: "Queue Cutover Retrospective: Redis Streams to Postgres"
description: "A short retrospective on our 2026-11-04 move from Redis streams to Postgres 16.4, including what we observed and what remains unknown."
date: "2026-12-28"
author: "Author not recorded"
canonical: "https://example.com/blog/queue-cutover-retrospective/"
lang: "en"
tags: ["postgres", "redis streams", "job queue"]
---

On 2026-11-04, we cut our queue over from Redis streams to Postgres 16.4, using `FOR UPDATE SKIP LOCKED`.

## Key takeaways

- Our queue moved from Redis streams to Postgres 16.4 on 2026-11-04.
- The worker harness dropped from 1,140 lines to 310 lines.
- No Redis stream lag alerts fired after the cutover window closed.
- Peak lock-wait duration during one monitoring outage, and the cause of an earlier duplicate-job event, are still open gaps.

## What changed

The queue now runs on Postgres 16.4 and uses `FOR UPDATE SKIP LOCKED`. The worker pool size is 38 worker processes.

The worker harness dropped from 1,140 lines to 310 lines — simpler to inspect, fewer moving parts.

## What we observed

No Redis stream lag alerts fired after the cutover window closed.

## What we don't know

[GAP: peak lock-wait duration during the 11-minute Prometheus outage on 2026-11-04 was never recorded]

[GAP: root cause of the 2026-10-19 duplicate-job event on the old Redis consumer group remains unconfirmed]

We also did not save any post-cutover incident retro meeting notes or developer quotes.

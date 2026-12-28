---
title: "Queue Cutover Retrospective: Redis Streams to Postgres"
description: "What our notes record about the 2026-11-04 queue cutover from Redis streams to Postgres 16.4, and which questions remain unrecorded or unconfirmed."
date: "2026-12-28"
author: "[GAP: author name not supplied]"
lang: "en"
tags: ["postgres", "redis streams", "queues"]
---

On 2026-11-04, we cut our queue over from Redis streams to Postgres 16.4, using `FOR UPDATE SKIP LOCKED`. The worker pool size is 38 worker processes.

## What changed in the worker harness?

The worker harness dropped from 1,140 lines to 310 lines — simpler to inspect, fewer moving parts.

## What did we observe after the cutover?

No Redis stream lag alerts fired after the cutover window closed.

## What remains unknown?

- **Peak lock-wait duration:** [GAP: peak lock-wait duration during the 11-minute Prometheus outage on 2026-11-04 was never recorded]
- **Duplicate-job event:** [GAP: root cause of the 2026-10-19 duplicate-job event on the old Redis consumer group remains unconfirmed]

We saved no post-cutover incident retro meeting notes or developer quotes.

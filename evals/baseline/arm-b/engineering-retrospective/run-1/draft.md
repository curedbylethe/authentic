---
title: "Queue Cutover Retrospective: Redis Streams to Postgres"
description: "Our 2026-11-04 queue cutover from Redis streams to Postgres 16.4: what changed, what we observed, and what remains unrecorded or unconfirmed."
date: "2026-12-28"
author: "Engineering Team"
canonical: "https://example.com/blog/queue-cutover-retrospective/"
lang: "en"
og_image_alt: "Plain abstract banner for the queue cutover retrospective"
tags: ["postgres", "redis streams", "queue migration"]
---

On 2026-11-04, we cut our queue over from Redis streams to Postgres 16.4.

## What changed in the cutover?

We moved the queue to Postgres using `FOR UPDATE SKIP LOCKED`. Our pool has 38 worker processes.

Our worker harness dropped from 1,140 lines to 310 lines — simpler to inspect, fewer moving parts.

## What did we observe afterward?

We saw no Redis stream lag alerts fire after the cutover window closed.

## What remains unknown?

- **[GAP: peak lock-wait duration during the 11-minute Prometheus outage on 2026-11-04 was never recorded]**
- **[GAP: root cause of the 2026-10-19 duplicate-job event on the old Redis consumer group remains unconfirmed]**

No post-cutover incident retro meeting notes or developer quotes were saved.

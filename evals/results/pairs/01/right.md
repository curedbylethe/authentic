---
title: "SQLite WAL Write Batching: Batched vs. Unbatched Writes"
description: "A benchmark and a field note disagree on p99 latency for batched SQLite WAL writes. Compare both before you choose a batch window."
date: "2026-10-03"
author: "Editorial draft"
canonical: "https://example.com/blog/sqlite-wal-write-batching/"
lang: "en"
og_image_alt: "Diagram contrasting many separate small write commits with writes grouped into fewer commits"
tags: ["SQLite", "WAL", "write batching"]
kicker: "SQLite"
---

# SQLite WAL Write Batching: Batched vs. Unbatched Writes

Test batching first if your workload has a single writer and no concurrent analytical readers: a Kestrel Systems benchmark shows higher throughput and lower p99 latency there. If dashboards or other readers run continuously, don't copy the benchmark's window. A Northwind Telemetry field note reports 41.0 ms p99 under that kind of load, so test with your readers running.

**Key Takeaways**

- In the benchmark, batching with a 5 ms window raised throughput from 2,400 to 19,800 writes/sec.
- In the same benchmark, p99 write latency fell from 18.4 ms to 6.2 ms.
- The field note reports 41.0 ms p99 with a batch window above 4 ms under mixed read/write load.
- A 5 ms window is above 4 ms, so the two p99 results conflict as guidance for that setting.
- Reducing the window to 2 ms lowered contention in the field, but throughput at 2 ms was not recorded.

## What did the benchmark measure?

Mira Solis of Kestrel Systems reported these results on 2026-09-14, using SQLite 3.46.1 with `journal_mode=WAL` and `synchronous=NORMAL` on a 4 vCPU Linux VM with NVMe SSD.

- **Unbatched (0 ms window):** 2,400 writes/sec, 18.4 ms p99 write latency, 2,400/sec fsync rate.
- **Batched (5 ms window):** 19,800 writes/sec, 6.2 ms p99 write latency, 200/sec fsync rate.

The batched run sustained more writes and reported far fewer fsyncs. The report does not isolate why, and it does not explain how the fsync rates relate to the `synchronous=NORMAL` setting. Confirm how fsyncs behave and are counted on your system before relying on that column. Neither source states whether p99 includes time spent waiting for a batch to close.

The conditions are narrow. There was a single writer thread, no concurrent analytical readers, and a fixed payload of 512 bytes per row. Checkpoint mode was PASSIVE and did not block the writer during the 10-minute run.

## What happened in the field?

Devon Park of Northwind Telemetry wrote on 2026-10-03 about a telemetry ingest latency spike, also on SQLite 3.46.1. The workload mixed ingestion writes with continuous dashboard readers.

Park reports that with a batch window above 4 ms, checkpoint contention pushed p99 write latency to 41.0 ms. Reducing the window to 2 ms lowered contention during peak dashboard refreshes. No data loss occurred during the incident.

The note's log excerpt includes these two entries:

```
2026-10-03T14:22:11Z wal_checkpoint busy=1 log=8421 checkpointed=6012
2026-10-03T14:22:19Z writer_wait_ms=41.0
```

The first shows a checkpoint reporting busy, with the `checkpointed` value lower than the `log` value. The second shows a writer wait equal to the reported p99 figure. Two log lines cannot establish a latency distribution or prove the cause on their own.

## Where do the two sources conflict?

They conflict on p99 write latency with batching at a window around the benchmark's setting.

- **Kestrel Systems benchmark:** 6.2 ms p99 at a 5 ms window, with a single writer and no concurrent analytical readers.
- **Northwind Telemetry field note:** 41.0 ms p99 at a window above 4 ms, with ingestion writes plus continuous dashboard readers.

The benchmark's 5 ms window falls inside the field note's "above 4 ms" range. One source shows batching at that setting with low tail latency; the other reports high tail latency in that range. Neither figure should be averaged with the other or treated as the correct one.

The difference in readers is a plausible explanation, because the field note attributes its latency to checkpoint contention under mixed load. It is not a proven one. The field note does not give the exact window used during the spike, hardware, `synchronous` setting, payload size or checkpoint mode. The sources therefore do not form a controlled comparison.

The field note also has no unbatched measurement. You cannot conclude from it that unbatched writes would have been faster under the same mixed load.

## Should you batch your writes?

Choose a starting point from your read pattern, then measure.

- **Single writer, no concurrent analytical readers:** test batching at 5 ms against unbatched writes. The evidence does not cover other payload sizes or hosts.
- **Continuous readers alongside ingestion:** test unbatched writes and a 2 ms window under peak read load. The evidence gives no throughput or p99 figure at 2 ms.
- **Unsure how reads behave:** measure with and without concurrent readers before rollout. The sources give no threshold specific to your system.

A time-window batcher can be sketched as follows. This is illustrative pseudocode, not code from either source, and it has not been tested.

```
loop:
    wait for a write
    collect further writes until window_ms has passed
    begin transaction
    apply collected writes
    commit
    acknowledge callers
```

Make `window_ms` configurable so you can change it without a redeploy. Acknowledge callers only after a successful commit, and return an error to them if it fails. A commit acknowledgment is not proof of power-loss durability, which neither source tested.

## What should you measure before rollout?

Run the same test unbatched and batched, with the readers you expect in production.

- Throughput in writes per second.
- p99 write latency, including time spent waiting for the batch to close.
- fsync rate.
- Checkpoint results, including `busy`, `log` and `checkpointed`.
- Behavior during peak dashboard refreshes, not only during quiet periods.

Neither source tests crash or power-loss durability. Check that separately against your own requirements.

## Sources

- Mira Solis, Kestrel Systems, "SQLite WAL Write Batching Benchmark", 2026-09-14.
- Devon Park, Northwind Telemetry, "Field Incident Note: Telemetry Ingest Latency Spike", 2026-10-03.

Both documents were supplied for this article and have no public links. Their results were not independently reproduced.

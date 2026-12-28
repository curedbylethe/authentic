---
title: "SQLite WAL Write Batching: Throughput Gains and a Latency Conflict"
description: "A benchmark and a field incident disagree on batched SQLite WAL write latency. What each measured, and how to decide whether to batch your writes."
date: "2026-12-28"
author: "Editorial draft"
canonical: "https://example.com/blog/sqlite-wal-write-batching/"
lang: "en"
tags: ["SQLite", "WAL", "write batching"]
---

Should you batch writes to SQLite in WAL mode? A Kestrel Systems benchmark says batching raised throughput and lowered tail latency. A Northwind Telemetry incident note reports much higher tail latency with a longer batch window under mixed load. Both used SQLite 3.46.1, and they should be read together.

> **Key Takeaways**
>
> - In the single-writer benchmark, a 5 ms batch window reached 19,800 writes/sec, against 2,400 writes/sec unbatched.
> - The sources conflict on batched p99 write latency: 6.2 ms in the benchmark, 41.0 ms in the field incident.
> - The workloads differ, so neither figure cancels the other.
> - If dashboards or other readers run alongside ingestion, test with them running before choosing a window.

## What did the benchmark measure?

Mira Solis of Kestrel Systems published the benchmark on 2026-09-14. It ran on a 4 vCPU Linux VM with an NVMe SSD, using `journal_mode=WAL` and `synchronous=NORMAL`.

| Mode | Batch window | Throughput | p99 write latency | fsync rate |
|---|---:|---:|---:|---:|
| Unbatched | 0 ms | 2,400 writes/sec | 18.4 ms | 2,400/sec |
| Batched | 5 ms | 19,800 writes/sec | 6.2 ms | 200/sec |

In this setup, the batched pattern was better on every reported measure: more writes, lower p99 latency and fewer fsync calls.

The conditions limit how far that result travels:

- A single writer thread ran, with no concurrent analytical readers.
- Each row carried a fixed 512 bytes of payload.
- Checkpoint mode was PASSIVE and did not block the writer during the 10-minute run.

## What did the field incident show?

Devon Park of Northwind Telemetry wrote the incident note on 2026-10-03. The workload mixed ingestion writes with continuous dashboard readers.

The note reports that with a batch window above 4 ms, checkpoint contention pushed p99 write latency to 41.0 ms. Reducing the window to 2 ms lowered contention during peak dashboard refreshes. No data was lost.

The log excerpt shows a busy checkpoint, followed by a writer wait (a line that is not a log entry is omitted here):

```text
2026-10-03T14:22:11Z wal_checkpoint busy=1 log=8421 checkpointed=6012
2026-10-03T14:22:19Z writer_wait_ms=41.0
```

## Where do the two sources conflict?

**The sources disagree on p99 write latency with batching.**

| Question | Benchmark | Field incident |
|---|---|---|
| Batched p99 write latency | 6.2 ms | 41.0 ms |
| Batch window | 5 ms | Above 4 ms |
| Readers | No concurrent analytical readers | Continuous dashboard readers |
| Writes | Single writer thread, 512-byte rows | Mixed ingestion writes |

The benchmark's 5 ms window falls in the range the incident note calls problematic, since it is above 4 ms.

The difference in readers is a plausible explanation, and the incident note attributes its latency to checkpoint contention under mixed read/write load. It is not a controlled comparison, though. The note does not state the host, storage, `synchronous` setting, row size or checkpoint mode, so other differences cannot be ruled out.

The evidence has further gaps:

- The note gives no unbatched measurement under mixed load. It does not show that turning batching off would have been faster.
- It gives no exact value for the problem window, only that it was above 4 ms.
- Throughput at 2 ms was not recorded.
- The log line labels 41.0 ms as `writer_wait_ms`, while the observations call 41.0 ms the p99 write latency. The excerpt alone does not show how that percentile was calculated.

## Should you batch your writes?

The answer depends on what else is using the database. The following is a recommendation drawn from the two sources, not a tested rule.

**If your workload resembles the benchmark**, with a single writer and no concurrent analytical readers, batching is a strong candidate. Start by testing a 5 ms window against your unbatched path.

**If readers run continuously**, as in the dashboard case, do not assume the benchmark latency applies. Test a 2 ms window as well as longer ones. The incident note supports 2 ms as a way to lower contention, but gives no throughput for it and no p99 figure.

**Before rollout**, measure these together under your own peak read load:

1. Write throughput.
2. p99 write latency.
3. fsync rate.
4. Checkpoint results, including `busy`, `log` and `checkpointed`.

Also decide whether your application can tolerate a write waiting for its batch window. Neither source discusses what happens to writes still queued in the application if the process stops, so define and test that behavior yourself. The incident's report of no data loss covers that incident only.

## Sources

- Mira Solis, Kestrel Systems, "SQLite WAL Write Batching Benchmark", 2026-09-14. Supplied document.
- Devon Park, Northwind Telemetry, "Field Incident Note: Telemetry Ingest Latency Spike", 2026-10-03. Supplied document.

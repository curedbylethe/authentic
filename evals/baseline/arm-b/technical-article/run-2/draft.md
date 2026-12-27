---
title: "Batched vs. Unbatched SQLite WAL Writes: What the Evidence Shows"
description: "A benchmark and a field incident disagree on p99 latency for batched SQLite WAL writes. What each measured, and how to decide whether to batch."
date: "2026-12-28"
author: "Unattributed draft"
canonical: "https://example.com/sqlite-wal-write-batching/"
lang: "en"
og_image_alt: "Abstract bars representing grouped database writes"
tags: ["SQLite", "WAL", "write batching"]
---

Batching raised throughput and lowered p99 write latency in a single-writer benchmark. A field incident with continuous readers saw p99 write latency climb to 41.0 ms once the batch window went above 4 ms. Treat batching as a setting to test under your own read load, not as a safe default.

> **Key Takeaways**
>
> - In the Kestrel Systems benchmark, a 5 ms batch window delivered 19,800 writes/sec against 2,400 writes/sec unbatched.
> - The same benchmark measured p99 write latency of 6.2 ms batched and 18.4 ms unbatched, with no concurrent analytical readers.
> - Northwind Telemetry's incident note reports 41.0 ms p99 above a 4 ms window under mixed read/write load.
> - The sources conflict on what batching does to p99 latency near 5 ms. Their workloads differ, and neither isolates the cause.

## What did the benchmark measure?

Mira Solis of Kestrel Systems reported these results on 2026-09-14, using SQLite 3.46.1:

| Mode | Batch window | Throughput | p99 write latency | fsync rate |
|---|---:|---:|---:|---:|
| Unbatched | 0 ms | 2,400 writes/sec | 18.4 ms | 2,400/sec |
| Batched | 5 ms | 19,800 writes/sec | 6.2 ms | 200/sec |

The batched run was better on every measured result: more writes, lower tail latency and fewer fsyncs.

The conditions were narrow:

- A 4 vCPU Linux VM with NVMe SSD
- `journal_mode=WAL` and `synchronous=NORMAL`
- A single writer thread and no concurrent analytical readers
- A fixed payload of 512 bytes per row
- PASSIVE checkpoint mode, which did not block the writer during the 10-minute run

## What happened in the field incident?

Devon Park of Northwind Telemetry wrote an incident note dated 2026-10-03, also on SQLite 3.46.1. The workload mixed ingestion writes with continuous dashboard readers.

With a batch window above 4 ms, checkpoint contention pushed p99 write latency to 41.0 ms. No data loss occurred. The note's log excerpt includes these lines:

```text
2026-10-03T14:22:11Z wal_checkpoint busy=1 log=8421 checkpointed=6012
2026-10-03T14:22:19Z writer_wait_ms=41.0
```

The second line records a writer wait of the same size as the reported p99. A single log line is not a percentile, and the note does not show how its p99 was calculated.

Reducing the window to 2 ms lowered contention during peak dashboard refreshes. The note did not record exact throughput at 2 ms, and it gives no p99 figure for that setting.

## Where do the sources conflict?

They conflict on p99 write latency with batching:

| Source | Batch window | p99 write latency | Load |
|---|---|---:|---|
| Kestrel Systems benchmark | 5 ms | 6.2 ms | Single writer, no concurrent analytical readers |
| Northwind Telemetry incident | Above 4 ms | 41.0 ms | Mixed writes and continuous dashboard readers |

The benchmark's 5 ms window falls inside the range the incident note associates with trouble. Neither figure should replace the other, and averaging them would describe no real system.

Reader load is the most visible difference, and the incident note attributes its spike to checkpoint contention under mixed load. That explanation is plausible but not established by comparing these documents. The incident note does not state its hardware, payload size, `synchronous` setting, checkpoint mode, exact batch window or throughput. No run here varies reader load while holding everything else fixed.

## Should you batch your writes?

The answer depends mostly on what reads the database while you write to it. The following is a recommendation drawn from the evidence above, not a measured result.

| Your situation | Suggested starting point |
|---|---|
| Single writer, no concurrent analytical readers | Trial a 5 ms window, the setting the benchmark measured |
| Continuous readers, such as dashboards | Start at 2 ms and test longer windows before adopting them |
| Readers present and no load test yet | Do not carry the benchmark's latency figure into your latency target |

Neither source measured unbatched writes under continuous readers. You therefore cannot conclude from them that turning batching off would have prevented the incident.

## How should you test it?

1. Reproduce your real read load, including peak dashboard refreshes, alongside the writer.
2. Run unbatched, 2 ms and 5 ms configurations with the same payload, hardware and `synchronous` setting.
3. Record throughput and p99 write latency for every configuration, including 2 ms.
4. Log checkpoint results, including the `busy`, `log` and `checkpointed` values, next to writer wait times.
5. Run long enough to cover checkpoints and read peaks, then choose the window that meets your latency target.

## Sources

- Mira Solis, "SQLite WAL Write Batching Benchmark," Kestrel Systems, 2026-09-14.
- Devon Park, "Field Incident Note: Telemetry Ingest Latency Spike," Northwind Telemetry, 2026-10-03.

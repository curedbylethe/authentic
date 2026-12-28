# Should You Batch SQLite WAL Writes? Check Your Readers First

Batching writes can greatly improve SQLite WAL throughput. Its effect on tail latency is less settled. A benchmark and a field incident note, both on SQLite 3.46.1, report very different p99 write latency with batching. Their workloads differ, and that matters for your decision.

## What the benchmark measured

Mira Solis of Kestrel Systems reported these results on 2026-09-14:

| Mode | Batch window | Throughput | p99 write latency | fsync rate |
|---|---:|---:|---:|---:|
| Unbatched | 0 ms | 2,400 writes/sec | 18.4 ms | 2,400/sec |
| Batched | 5 ms | 19,800 writes/sec | 6.2 ms | 200/sec |

In this test, batching raised throughput, lowered p99 write latency and reduced the fsync rate.

The conditions were specific:

- A 4 vCPU Linux VM with an NVMe SSD
- `journal_mode=WAL` and `synchronous=NORMAL`
- A single writer thread, with no concurrent analytical readers
- A fixed payload of 512 bytes per row
- PASSIVE checkpoint mode, which did not block the writer during the 10-minute run

## What the field incident showed

Devon Park of Northwind Telemetry wrote on 2026-10-03 about a telemetry ingest latency spike. The workload mixed ingestion writes with continuous dashboard readers.

- With a batch window above 4 ms, checkpoint contention pushed p99 write latency to 41.0 ms.
- Reducing the window to 2 ms lowered contention during peak dashboard refreshes.
- No data loss occurred during the incident.

The note's log excerpt shows a checkpoint reporting busy, with fewer frames checkpointed than were in the log, followed by a writer wait:

```text
2026-10-03T14:22:11Z wal_checkpoint busy=1 log=8421 checkpointed=6012
2026-10-03T14:22:19Z writer_wait_ms=41.0
```

## Where the sources conflict

| Source | Batch window | p99 write latency with batching | Workload |
|---|---|---:|---|
| Benchmark report | 5 ms | 6.2 ms | Single writer, no concurrent analytical readers |
| Field incident note | Above 4 ms | 41.0 ms | Mixed ingestion writes and continuous dashboard readers |

The benchmark's 5 ms window falls within the incident's "above 4 ms" range, yet the reported latencies are far apart. The benchmark shows batching improving on the unbatched p99 of 18.4 ms. The incident reports a batched p99 well above that figure, although that baseline comes from a different test and is not a like-for-like comparison.

The difference in readers and checkpoint contention is a plausible explanation, but these sources do not prove it. The incident note does not give its hardware, `synchronous` setting, checkpoint mode, payload size or exact batch window. Neither source isolates the effect of adding readers while holding everything else constant.

Neither number should be discarded or averaged with the other. Each describes what was reported under its own conditions.

## What remains unknown

- **Throughput at 2 ms:** the incident note did not record it.
- **Latency at 2 ms:** the note reports lower contention but gives no p99 value.
- **Unbatched behavior with readers:** the note provides no unbatched baseline, so it does not show whether turning batching off would have done better.

## Deciding for your system

**If your workload resembles the benchmark**, with a single writer and no concurrent analytical readers, batching at 5 ms is a strong candidate. Confirm the gain on your own hardware and payloads.

**If readers run continuously alongside ingestion**, as with live dashboards, do not assume the benchmark's latency will carry over. Test a shorter window, such as 2 ms, and measure both throughput and latency before adopting it.

In either case:

- Compare unbatched and batched writes under the same conditions.
- Include realistic reader activity, especially peak refresh periods.
- Track p99 write latency alongside throughput.
- Watch `wal_checkpoint` results and writer wait times.
- Run long enough for checkpoint behavior to show up in your measurements.

The evidence supports batching as a way to raise throughput in the tested single-writer setup. It does not support treating any particular batch window as safe for tail latency under mixed read/write load.

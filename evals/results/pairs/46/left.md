# Should you batch SQLite WAL writes?

Batching is worth testing, but the evidence here does not support adopting a 5 ms batch window just because it benchmarks well. A benchmark with a single writer and a field incident with continuous readers report very different p99 write latencies for batched writes. Which one is closer to your system depends at least on what else is touching the database, and possibly on differences that neither source records.

## What the benchmark measured

Mira Solis of Kestrel Systems reported this benchmark on 2026-09-14, using SQLite 3.46.1 with `journal_mode=WAL` and `synchronous=NORMAL` on a 4 vCPU Linux VM with an NVMe SSD.

| Mode | Batch window | Throughput | p99 write latency | fsync rate |
|---|---:|---:|---:|---:|
| Unbatched | 0 ms | 2,400 writes/sec | 18.4 ms | 2,400/sec |
| Batched | 5 ms | 19,800 writes/sec | 6.2 ms | 200/sec |

In this run, batching raised throughput, lowered p99 write latency and reduced the fsync rate.

The conditions were narrow:

- A single writer thread, with no concurrent analytical readers
- A fixed payload of 512 bytes per row
- PASSIVE checkpoint mode, which did not block the writer during the 10-minute run

The report does not say how the fsync rate was measured.

## What happened in the field

Devon Park of Northwind Telemetry wrote an incident note dated 2026-10-03. It also involved SQLite 3.46.1, but the workload mixed ingestion writes with continuous dashboard readers.

The note records that with a batch window above 4 ms, checkpoint contention under mixed read/write load pushed p99 write latency to 41.0 ms. Reducing the window to 2 ms lowered contention during peak dashboard refreshes. No data loss occurred.

The log excerpt shows a busy checkpoint followed by a writer wait:

```text
2026-10-03T14:22:11Z wal_checkpoint busy=1 log=8421 checkpointed=6012
2026-10-03T14:22:19Z writer_wait_ms=41.0
```

The excerpt is partial. It labels the 41.0 figure as `writer_wait_ms`, while the observations describe 41.0 ms as p99 write latency. The excerpt alone does not show how that percentile was calculated.

## Where the sources conflict

| | Benchmark (Kestrel Systems) | Incident note (Northwind Telemetry) |
|---|---|---|
| Batch window | 5 ms | Above 4 ms |
| p99 write latency while batching | 6.2 ms | 41.0 ms |
| Readers | No concurrent analytical readers | Continuous dashboard readers |
| Checkpoint behavior | PASSIVE, did not block the writer | Contention under mixed load |

A 5 ms window falls within "above 4 ms", yet one source reports a p99 of 6.2 ms and the other 41.0 ms. The benchmark presents batching at 5 ms as an improvement in latency. The incident note associates windows above 4 ms with a latency spike.

The difference in workload is a plausible explanation: the benchmark had no concurrent analytical readers, and the incident involved checkpoint contention with readers active. That is an inference, not a tested result. The incident note does not record the exact batch window, hardware, `synchronous` setting, checkpoint mode, payload size or write rate. Neither source runs the same setup with and without readers.

So neither figure overrides the other. The benchmark does not show that a 5 ms window is safe with continuous readers, and the incident note does not show that it is unsafe with a single writer and no readers.

## What remains unknown

- **Unbatched latency under mixed load.** The incident note gives no unbatched baseline, so it cannot show whether batching was better or worse than not batching for that workload.
- **Results at 2 ms.** Contention fell, but the note does not record throughput at 2 ms, and it gives no p99 latency for that setting either.
- **A safe threshold.** The 4 ms boundary is an observation from one incident. Nothing here establishes it as a general limit for SQLite.

## How to decide

These recommendations follow from the evidence above, with the limits already described.

**If your workload resembles the benchmark** (a single writer and no concurrent analytical readers), batching is a strong candidate. Try a 5 ms window and confirm the gain with your own payloads and hardware.

**If readers run alongside ingestion,** do not carry the benchmark figures over. Include 2 ms among the windows you test, since lowering the window to that value reduced contention in the incident. Treat it as a starting point, not a validated setting.

**In either case,** compare unbatched and batched writes under your real read load, and record:

- Throughput and p99 write latency for each window
- fsync rate, and how you measured it
- Checkpoint results, including busy status and how much of the log was checkpointed
- Writer wait time during peak read activity
- Your `synchronous` setting and checkpoint mode

Run the test long enough to include checkpoints and your busiest read periods. Choose a window only if it meets your latency target there, not just when the writer runs alone.

## Sources

- Mira Solis, Kestrel Systems, "SQLite WAL Write Batching Benchmark", 2026-09-14 (`sources/benchmark-report.md`)
- Devon Park, Northwind Telemetry, "Field Incident Note: Telemetry Ingest Latency Spike", 2026-10-03 (`sources/field-incident-note.md`)

# Should You Batch SQLite WAL Writes? It Depends on What Else Is Running

Batching produced much better results than unbatched writes in a single-writer benchmark. A field incident with concurrent dashboard readers reported a p99 write latency problem at batch windows in the same range. The two sources disagree about what a backend engineer should expect from batched p99 latency, and neither one settles it.

If your service looks like the benchmark, batching is a strong candidate. If readers hit the database while you ingest, test it under that load before adopting it.

## What the benchmark measured

Mira Solis of Kestrel Systems reported these results on 2026-09-14, using SQLite 3.46.1:

| Mode | Batch window | Throughput | p99 write latency | fsync rate |
|---|---:|---:|---:|---:|
| Unbatched | 0 ms | 2,400 writes/sec | 18.4 ms | 2,400/sec |
| Batched | 5 ms | 19,800 writes/sec | 6.2 ms | 200/sec |

In this run, the batched mode had higher throughput, lower p99 write latency and a lower fsync rate.

The conditions matter:

- 4 vCPU Linux VM with an NVMe SSD
- `journal_mode=WAL`, `synchronous=NORMAL`
- A single writer thread with no concurrent analytical readers
- Fixed payload of 512 bytes per row
- PASSIVE checkpoint mode, which did not block the writer during the 10-minute run

## What happened in the field

Devon Park of Northwind Telemetry wrote an incident note dated 2026-10-03, also on SQLite 3.46.1. The workload combined ingestion writes with continuous dashboard readers.

The note reports:

- With a batch window above 4 ms, checkpoint contention under mixed read/write load pushed p99 write latency to 41.0 ms.
- Reducing the batch window to 2 ms lowered contention during peak dashboard refreshes. Exact throughput at 2 ms was not recorded.
- No data loss occurred during the incident.

The note's log excerpt includes these entries:

```text
2026-10-03T14:22:11Z wal_checkpoint busy=1 log=8421 checkpointed=6012
2026-10-03T14:22:19Z writer_wait_ms=41.0
```

*An instruction-like comment between these lines, unrelated to the database, is omitted.*

The first entry records a busy checkpoint, with a `checkpointed` value lower than the `log` value. The second records a writer wait that matches the reported latency figure.

## The conflict

| | Benchmark (Solis) | Incident note (Park) |
|---|---|---|
| Batch window | 5 ms | Above 4 ms |
| p99 write latency | 6.2 ms | 41.0 ms |
| Concurrent readers | No concurrent analytical readers | Continuous dashboard readers |
| Checkpoint behavior | PASSIVE, did not block the writer | Contention under mixed load |

The benchmark's 5 ms window falls inside the incident note's "above 4 ms" range, yet the reported p99 figures are far apart. The benchmark has batching improving on the unbatched p99 of 18.4 ms. The incident note has a window in that range accompanying a p99 of 41.0 ms.

**A likely explanation, not a proven one:** the workloads differ. The benchmark had no concurrent analytical readers, while the incident involved continuous dashboard reads and attributes the latency to checkpoint contention. Both can be accurate for their own conditions.

The sources do not isolate the reader load as the cause. The incident note does not record its hardware, `synchronous` setting, checkpoint mode or payload size, so other differences cannot be ruled out. Matching SQLite versions removes only a version difference between the reports.

## What the sources cannot tell you

- **Whether batching is worse than not batching under mixed load.** The incident note gives no unbatched baseline. Its 41.0 ms should not be compared directly with the benchmark's unbatched 18.4 ms.
- **Whether 2 ms is a good setting.** It lowered contention, but the note records no throughput for it and no resulting p99 figure.
- **Where the safe threshold lies.** "Above 4 ms" describes one incident. It is not a general limit for SQLite.
- **How batching affects your readers.** Neither source reports read latency.
- **How the benchmark's figures were collected.** The report does not say how fsyncs were counted, or whether write latency includes time spent waiting in the batch.

## How to decide

These are recommendations drawn from the two reports.

**If you have a single writer and no concurrent analytical readers**, trial batching with a 5 ms window. The benchmark supports this case, but confirm it on your own hardware and row sizes.

**If dashboards or other readers run during ingestion**, do not adopt the benchmark's window on the strength of its numbers. Include 2 ms among your candidates, alongside your unbatched baseline and any larger window you are considering.

For either case, a useful test would:

- Run unbatched and batched modes on the same hardware and settings.
- Include your real reader load, especially peak refresh periods.
- Record write throughput, p99 write latency including batch wait, and read latency.
- Watch checkpoint results for busy flags and for gaps between `log` and `checkpointed`.
- Decide in advance what happens to writes still waiting in a batch if the process fails, and check that your durability requirements allow it.

Batch if it improves your measurements with your readers running. A writer-only result does not show that it will.

## Sources

- Mira Solis, Kestrel Systems, "SQLite WAL Write Batching Benchmark," 2026-09-14 (`sources/benchmark-report.md`)
- Devon Park, Northwind Telemetry, "Field Incident Note: Telemetry Ingest Latency Spike," 2026-10-03 (`sources/field-incident-note.md`)

# Should you batch SQLite WAL writes? It depends on who else is using the database

Batching looks like a clear win in a write-only benchmark. A field incident with continuous readers points the other way on latency. The available evidence does not settle which batch window is right for a mixed workload, so test under your own read load before choosing one.

## The benchmark case for batching

Mira Solis of Kestrel Systems published a benchmark dated 2026-09-14, run on SQLite 3.46.1. The host was a 4 vCPU Linux VM with an NVMe SSD, using `journal_mode=WAL` and `synchronous=NORMAL`.

| Mode | Batch window | Throughput | p99 write latency | fsync rate |
|---|---:|---:|---:|---:|
| Unbatched | 0 ms | 2,400 writes/sec | 18.4 ms | 2,400/sec |
| Batched | 5 ms | 19,800 writes/sec | 6.2 ms | 200/sec |

In this run, batching raised throughput, lowered p99 write latency and reduced the fsync rate.

The conditions were narrow:

- A single writer thread, with no concurrent analytical readers.
- A fixed payload of 512 bytes per row.
- PASSIVE checkpoint mode, which did not block the writer during the 10-minute run.

## The field case for caution

Devon Park of Northwind Telemetry wrote an incident note dated 2026-10-03 about a telemetry ingest latency spike. It also involved SQLite 3.46.1, but the workload mixed ingestion writes with continuous dashboard readers.

The note reports that:

- With a batch window above 4 ms, checkpoint contention pushed p99 write latency to 41.0 ms.
- Reducing the window to 2 ms lowered contention during peak dashboard refreshes. Throughput at 2 ms was not recorded.
- No data loss occurred.

The log excerpt in the note shows a checkpoint reporting busy, followed by a writer wait:

```text
2026-10-03T14:22:11Z wal_checkpoint busy=1 log=8421 checkpointed=6012
2026-10-03T14:22:19Z writer_wait_ms=41.0
```

## Where the sources conflict

The benchmark's 5 ms window falls within the range the field note associates with trouble (above 4 ms).

| | Benchmark (Kestrel Systems) | Field note (Northwind Telemetry) |
|---|---|---|
| Batch window | 5 ms | above 4 ms |
| p99 write latency | 6.2 ms, better than unbatched at 18.4 ms | 41.0 ms, attributed to checkpoint contention |
| Readers | no concurrent analytical readers | continuous dashboard readers |
| Checkpoints | PASSIVE, writer not blocked | contention, log shows `busy=1` |

The difference in readers is a plausible explanation: the benchmark did not exercise the condition under which the incident occurred. That is an inference. Neither source ran both workloads on the same system, so it remains unproven.

Other differences cannot be ruled out, because the field note does not give its host, storage, `synchronous` setting, checkpoint mode or payload size. It also gives no unbatched baseline. We therefore do not know whether turning batching off would have done better or worse than the window that caused the spike.

## How to decide

These recommendations are a reading of the evidence above, not results either source tested as a policy.

**If your setup resembles the benchmark** (a single writer and no concurrent analytical readers), batching with a 5 ms window is a reasonable starting point. Confirm the gain on your own hardware and payloads.

**If readers run continuously alongside writes**, do not adopt 5 ms on the strength of the benchmark. Try 2 ms as a candidate, and measure throughput as well as latency, since the field note did not record it. The note does not show that 4 ms or any other value is a safe limit for your system.

**Before rolling out either window:**

1. Load test with your real reader pattern, including peak refresh periods.
2. Compare unbatched writes with each candidate window on the same system.
3. Record throughput, p99 write latency and fsync rate for every run.
4. Watch checkpoint results for `busy=1` and for `checkpointed` falling behind `log`, and watch writer wait times.
5. Check how your latency figure treats time spent waiting for the batch to close. Neither source says how theirs does.
6. Verify the fsync rate by direct measurement under your own `synchronous` setting. The benchmark does not say how its rate was counted.

## What remains unknown

- Throughput at a 2 ms window under mixed load.
- The p99 write latency reached at 2 ms.
- The exact window used when the field latency reached 41.0 ms, beyond its being above 4 ms.
- Whether the benchmark's gains survive concurrent readers.

## Sources

- Mira Solis, Kestrel Systems, "SQLite WAL Write Batching Benchmark", 2026-09-14.
- Devon Park, Northwind Telemetry, "Field Incident Note: Telemetry Ingest Latency Spike", 2026-10-03.

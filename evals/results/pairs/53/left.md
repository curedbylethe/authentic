# Should you batch SQLite WAL writes? It depends on what your readers are doing

Batching produced much higher throughput and lower p99 write latency in a writer-only benchmark. A field incident with continuous dashboard readers reports the opposite latency risk for batch windows above 4 ms. The benchmark's 5 ms window falls in that range, so do not carry its latency result over to a mixed read/write service without testing it there.

## What the benchmark measured

Mira Solis of Kestrel Systems reported these results on 2026-09-14, using SQLite 3.46.1:

| Mode | Batch window | Throughput | p99 write latency | fsync rate |
|---|---:|---:|---:|---:|
| Unbatched | 0 ms | 2,400 writes/sec | 18.4 ms | 2,400/sec |
| Batched | 5 ms | 19,800 writes/sec | 6.2 ms | 200/sec |

The conditions were:

- A 4 vCPU Linux VM with NVMe SSD storage
- `journal_mode=WAL` and `synchronous=NORMAL`
- A single writer thread with no concurrent analytical readers
- A fixed payload of 512 bytes per row
- PASSIVE checkpoint mode, which did not block the writer during the 10-minute run

Under these conditions, the batched run did better on every measure in the table.

## What the field incident observed

Devon Park of Northwind Telemetry described a telemetry ingest latency spike in a note dated 2026-10-03, also on SQLite 3.46.1. The workload mixed ingestion writes with continuous dashboard readers.

The note records that:

- With a batch window above 4 ms, checkpoint contention pushed p99 write latency to 41.0 ms.
- Reducing the window to 2 ms lowered contention during peak dashboard refreshes.
- No data was lost.

The note's log excerpt includes these entries:

```text
2026-10-03T14:22:11Z wal_checkpoint busy=1 log=8421 checkpointed=6012
2026-10-03T14:22:19Z writer_wait_ms=41.0
```

The first shows a checkpoint reporting busy, with the checkpointed value behind the log value. The second shows a writer wait that matches the reported p99 figure. A single log entry does not establish a percentile.

## Where the sources conflict

| | Benchmark | Field incident |
|---|---|---|
| Batch window | 5 ms | Above 4 ms |
| p99 write latency | 6.2 ms | 41.0 ms |
| Readers | No concurrent analytical readers | Continuous dashboard readers |
| Checkpoints | PASSIVE, writer not blocked | Contention reported |

The benchmark associates a 5 ms window with low write latency. The incident associates windows above 4 ms with high write latency. These findings cannot both hold as general guidance for choosing a window.

The difference in readers is a plausible explanation, because the incident ties the spike to checkpoint contention under mixed load. That is an inference, not a demonstrated cause. The field note does not give its host, storage, `synchronous` setting, payload size, checkpoint mode or exact batch window. Any of these could differ from the benchmark. The matching SQLite version only removes a version difference as an explanation.

## What neither source tells you

- **Whether unbatched writes would have done better during the incident.** The note gives no unbatched baseline for the mixed workload.
- **What 2 ms delivers.** The note says contention fell, but it did not record throughput at that window and gives no p99 figure for it.
- **Where the safe limit is.** "Above 4 ms" does not show that 4 ms or any smaller window is safe for your service.
- **How batching behaves with readers in a controlled test.** The benchmark excluded concurrent analytical readers.

## How to decide

These recommendations are a judgment drawn from the evidence above.

**If your service resembles the benchmark**, with a single writer and no concurrent analytical readers, batching is worth adopting after you confirm the gain on your own hardware. A 5 ms window is a reasonable starting candidate.

**If readers run continuously alongside ingestion**, do not default to 5 ms. Test unbatched writes, a 2 ms window and a 5 ms window under your real read load. Treat 2 ms as a candidate to measure, not a proven setting.

In either case:

- Run with your real payload sizes, `synchronous` setting and storage.
- Include peak read periods, such as dashboard refreshes.
- Record throughput and p99 write latency for every window, including the unbatched baseline.
- Measure the fsync rate yourself instead of assuming the benchmark's figures will apply.
- Log checkpoint results and writer wait times so you can see whether latency spikes coincide with checkpoint contention.

Also decide whether your application can accept writes waiting for a batch to commit, and what should happen to a pending batch if the process fails. Neither source evaluates that tradeoff. The incident's lack of data loss is not a durability guarantee for batching.

# Should You Batch SQLite WAL Writes? Check Your Readers First

Batching raised throughput and lowered p99 write latency in a writer-only benchmark. A field incident under mixed read/write load reports high p99 latency at batch windows that include the one the benchmark used. If your database serves readers while it ingests, don't adopt the benchmark's window without testing it under your own read load.

## The sources

| | Benchmark report | Field incident note |
|---|---|---|
| Author | Mira Solis, Kestrel Systems | Devon Park, Northwind Telemetry |
| Date | 2026-09-14 | 2026-10-03 |
| SQLite version | 3.46.1 | 3.46.1 |
| Workload | Single writer thread, no concurrent analytical readers | Mixed ingestion writes and continuous dashboard readers |

## What the benchmark measured

| Mode | Batch window | Throughput | p99 write latency | fsync rate |
|---|---:|---:|---:|---:|
| Unbatched | 0 ms | 2,400 writes/sec | 18.4 ms | 2,400/sec |
| Batched | 5 ms | 19,800 writes/sec | 6.2 ms | 200/sec |

In this test, batching did better on every reported measure: more writes per second, lower p99 latency and fewer fsyncs.

The conditions were a 4 vCPU Linux VM with NVMe SSD, `journal_mode=WAL`, `synchronous=NORMAL` and a fixed payload of 512 bytes per row. Checkpoint mode was PASSIVE, and checkpointing did not block the writer during the 10-minute run.

## What the field incident observed

Devon Park's note reports that, with a batch window above 4 ms, checkpoint contention under mixed load pushed p99 write latency to 41.0 ms. Reducing the window to 2 ms lowered contention during peak dashboard refreshes. No data loss occurred during the incident.

The note's log excerpt records a checkpoint with `busy=1`, `log=8421` and `checkpointed=6012`, followed by `writer_wait_ms=41.0`.

The note does not record throughput at 2 ms, so it cannot tell you how much of the batching gain survives at that setting.

## Where the sources conflict

**The sources disagree about what to expect from a 5 ms batch window.**

- The benchmark ran a 5 ms window and measured p99 write latency of 6.2 ms, lower than the unbatched 18.4 ms.
- The field note says windows above 4 ms, a range that includes 5 ms, pushed p99 write latency to 41.0 ms under mixed load. That is also higher than the benchmark's unbatched figure, although the two come from different setups and are not a like-for-like comparison.

The most visible difference between them is concurrent reads. The benchmark had no analytical readers, while the incident had continuous dashboard readers and attributes the latency to checkpoint contention. A reasonable inference is that readers change the result. These sources do not prove it, because neither one varies the read load while holding everything else fixed.

The matching SQLite version makes a version difference an unlikely explanation. Other causes remain open: the field note does not state its host, storage, `synchronous` setting, payload size, checkpoint mode or exact batch window during the spike.

## Deciding for your system

These recommendations are judgments drawn from the evidence above.

**If your workload resembles the benchmark** (a single writer and no concurrent analytical readers), batching is worth adopting on a trial basis. A 5 ms window is a tested starting point. Confirm the gain on your own hardware and payloads.

**If readers run continuously alongside ingestion**, treat the window as a setting to test under load. Include 2 ms among the candidates and compare it with unbatched writes. Do not assume 2 ms is optimal or that 4 ms is a general limit; both come from one incident.

**In either case, measure:**

- Throughput and p99 write latency together, including during peak read activity
- Checkpoint results (`busy`, `log`, `checkpointed`) and writer wait time
- A run long enough and busy enough to show checkpoint contention if your workload produces it

## What these sources don't answer

- Whether unbatched writes would have avoided the incident. The field note reports no unbatched measurement.
- How batched latency was timed, including whether the p99 figure counts time spent waiting in the batch window.
- How fsyncs were counted in the benchmark.
- When a write is acknowledged to the caller, and what a crash during a batch window would lose. Check this in your own design before batching data you cannot replay. The absence of data loss in the incident does not establish crash safety.

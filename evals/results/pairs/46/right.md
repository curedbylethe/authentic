# Should You Batch SQLite WAL Writes? It Depends on Who Else Is Using the Database

Batching can greatly improve write throughput in SQLite's write-ahead log (WAL) mode. Whether it also improves tail latency is less clear. A controlled benchmark and a field incident, both on SQLite 3.46.1, report very different p99 write latencies for batched writes.

## The benchmark case for batching

On 2026-09-14, Mira Solis of Kestrel Systems reported results from a 4 vCPU Linux VM with NVMe SSD storage, using `journal_mode=WAL` and `synchronous=NORMAL`.

| Mode | Batch window | Throughput | p99 write latency | fsync rate |
|---|---:|---:|---:|---:|
| Unbatched | 0 ms | 2,400 writes/sec | 18.4 ms | 2,400/sec |
| Batched | 5 ms | 19,800 writes/sec | 6.2 ms | 200/sec |

In this test, batching raised throughput, lowered p99 write latency, and reduced the fsync rate.

The conditions matter:

- There was a single writer thread and no concurrent analytical readers.
- Each row had a fixed 512-byte payload.
- Checkpoints ran in PASSIVE mode and did not block the writer during the 10-minute run.

## The field incident

On 2026-10-03, Devon Park of Northwind Telemetry documented a latency spike in a telemetry ingest system with mixed ingestion writes and continuous dashboard readers.

With a batch window above 4 ms, checkpoint contention pushed p99 write latency to 41.0 ms. The note's log excerpt includes these two entries:

```text
2026-10-03T14:22:11Z wal_checkpoint busy=1 log=8421 checkpointed=6012
2026-10-03T14:22:19Z writer_wait_ms=41.0
```

Reducing the window to 2 ms lowered contention during peak dashboard refreshes. The note did not record exact throughput at that setting. It reports that no data was lost during the incident.

## Where the sources conflict

**The two sources disagree on p99 write latency with batching.**

| | Benchmark (Kestrel Systems) | Field incident (Northwind Telemetry) |
|---|---|---|
| p99 write latency with batching | **6.2 ms** | **41.0 ms** |
| Batch window | 5 ms | Above 4 ms |
| Concurrency | Single writer, no concurrent analytical readers | Mixed writes and continuous dashboard readers |
| Checkpoint behavior | PASSIVE, did not block the writer | Checkpoint contention |

A 5 ms window falls within "above 4 ms," but the field note's exact window is unknown, so batch size cannot be ruled in or out as part of the difference. Read concurrency and checkpoint contention are the most visible differences, and the field note attributes its spike to contention under mixed load. However, the sources do not include a controlled test that isolates that cause.

Other limits on the comparison:

- The field note gives no unbatched baseline, so it does not show whether batching was better or worse than not batching for that workload.
- It does not state the hardware, payload size, `synchronous` setting, or checkpoint mode.
- It does not give the exact batch window that produced 41.0 ms.
- The log line with that value is labeled `writer_wait_ms`, and the excerpt does not show how it relates to the p99 calculation.

Neither figure should be treated as the expected latency for your system.

## What this means for your decision

**If your workload resembles the benchmark** (one writer and no concurrent analytical readers), batching is a strong candidate. A 5 ms window performed well on both throughput and p99 latency in that setup.

**If you serve continuous readers while ingesting**, do not assume the benchmark's latency gain will carry over. Test under realistic read load before choosing a window. The field note's move to 2 ms is a useful setting to include in that test, but it is not a proven optimum: the note records neither its throughput nor a p99 latency for it.

## Before you roll it out

- Compare unbatched writes with several batch windows, including 2 ms and 5 ms.
- Run the test with your real reader pattern, including peak refresh periods.
- Measure throughput, p99 write latency, and fsync rate together.
- Monitor checkpoint results, including the `busy`, `log`, and `checkpointed` values, alongside writer wait time.
- Record your hardware, payload size, `synchronous` setting, and checkpoint mode so results can be compared.

**Bottom line:** the benchmark shows that batching can deliver large gains in an isolated write workload. The field incident shows that a batched system with active readers can still have high tail latency. Base your choice of window on a test that includes both.

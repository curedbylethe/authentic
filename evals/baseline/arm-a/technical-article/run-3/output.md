# Should You Batch SQLite WAL Writes? It Depends on What Else Is Running

Batching writes in SQLite's WAL mode can raise throughput and cut tail latency. It can also be part of a latency problem when readers are active. A benchmark and a field incident note, both on SQLite 3.46.1, point in different directions on batch windows of around this size.

## The case for batching: a writer-only benchmark

Mira Solis of Kestrel Systems reported this benchmark on 2026-09-14:

| Mode | Batch window | Throughput | p99 write latency | fsync rate |
|---|---:|---:|---:|---:|
| Unbatched | 0 ms | 2,400 writes/sec | 18.4 ms | 2,400/sec |
| Batched | 5 ms | 19,800 writes/sec | 6.2 ms | 200/sec |

In this test, batching delivered much higher throughput, lower p99 write latency and far fewer fsyncs.

The conditions matter:

- **Host:** 4 vCPU Linux VM with an NVMe SSD
- **Settings:** `journal_mode=WAL`, `synchronous=NORMAL`
- **Concurrency:** a single writer thread with no concurrent analytical readers
- **Payload:** fixed at 512 bytes per row
- **Checkpointing:** PASSIVE mode, which did not block the writer during the 10-minute run

## The warning: an incident under mixed load

Devon Park of Northwind Telemetry wrote a field incident note dated 2026-10-03, covering a telemetry ingest latency spike. The workload combined ingestion writes with continuous dashboard readers.

The note reports that:

- With a batch window above 4 ms, checkpoint contention under mixed read/write load pushed p99 write latency to 41.0 ms.
- Reducing the window to 2 ms lowered contention during peak dashboard refreshes. Throughput at 2 ms was not recorded in the note.
- No data loss occurred.

The log excerpt shows a checkpoint reporting busy, followed by a long writer wait:

```text
2026-10-03T14:22:11Z wal_checkpoint busy=1 log=8421 checkpointed=6012
[passage omitted]
2026-10-03T14:22:19Z writer_wait_ms=41.0
```

## Where the sources conflict

**The benchmark found that a 5 ms batch window gave a p99 write latency of 6.2 ms, better than unbatched. The incident note found that windows above 4 ms led to a p99 write latency of 41.0 ms.** A 5 ms window falls in the range the incident note associates with trouble.

The benchmark also says checkpoints did not block the writer, while the incident note attributes its latency spike to checkpoint contention.

The most visible difference is the workload. The benchmark had no concurrent analytical readers, while the incident had continuous dashboard readers. That is a plausible explanation for the disagreement, but neither source tests it by running both workloads under otherwise identical conditions.

## What the evidence does not tell you

- **Comparability:** The incident note does not state its hardware, storage, `synchronous` setting, payload size or checkpoint mode.
- **Incident baseline:** It gives no unbatched measurement, so it does not show that turning batching off would have done better.
- **The 2 ms option:** It reports lower contention, but no throughput and no p99 latency figure.
- **The threshold:** "Above 4 ms" is an observation from one workload. It should not be treated as a general SQLite limit.

## Deciding for your system

**If your workload resembles the benchmark** (a single writer without concurrent analytical readers), batching is a strong candidate. Start by testing a 5 ms window against your unbatched baseline.

**If readers run continuously alongside writes**, do not carry the benchmark result over. Test a 2 ms window as well as unbatched writes and longer windows, with realistic reader traffic. Treat 2 ms as a candidate to measure, not a proven setting.

In either case:

- Measure throughput and p99 write latency together.
- Include peak read activity, such as dashboard refreshes, in the test.
- Watch checkpoint results (`busy`, `log`, `checkpointed`) and writer wait time.
- Record your `synchronous` setting, checkpoint mode, hardware and payload size so results can be compared.
- Make the batch window configurable so you can reduce it without a code change.

Batching is worth testing, but choose the window using your own mix of readers and writers.

# Should You Batch SQLite WAL Writes? Test With Your Readers Running

Batching looks like a clear win in a writer-only benchmark. A field incident with concurrent readers reports much worse tail latency in an overlapping range of batch windows. Both sources list SQLite 3.46.1. If your service reads while it writes, don't pick a batch window from the benchmark alone.

## The benchmark: batching wins with a single writer

Mira Solis of Kestrel Systems reported this comparison on 2026-09-14.

| Mode | Batch window | Throughput | p99 write latency | fsync rate |
|---|---:|---:|---:|---:|
| Unbatched | 0 ms | 2,400 writes/sec | 18.4 ms | 2,400/sec |
| Batched | 5 ms | 19,800 writes/sec | 6.2 ms | 200/sec |

In this test, the batched pattern had higher throughput, lower p99 write latency and a lower fsync rate.

The conditions matter:

- 4 vCPU Linux VM with NVMe SSD
- `journal_mode=WAL`, `synchronous=NORMAL`
- A single writer thread and no concurrent analytical readers
- A fixed payload of 512 bytes per row
- PASSIVE checkpoint mode, which did not block the writer during the 10-minute run

## The incident: high latency with readers active

Devon Park of Northwind Telemetry wrote a field note dated 2026-10-03 about a latency spike in telemetry ingest. The workload mixed ingestion writes with continuous dashboard readers.

The note records that with a batch window above 4 ms, checkpoint contention under mixed read/write load pushed p99 write latency to 41.0 ms. Reducing the window to 2 ms lowered contention during peak dashboard refreshes. No data loss occurred during the incident.

The log excerpt in the note includes these entries:

```text
2026-10-03T14:22:11Z wal_checkpoint busy=1 log=8421 checkpointed=6012
2026-10-03T14:22:19Z writer_wait_ms=41.0
```

The first entry shows a checkpoint flagged busy, with the `checkpointed` value behind the `log` value. The second shows a writer wait of 41.0 ms. That matches the reported p99 figure, but a single wait entry is not a percentile calculation.

## Where the sources conflict

| | Benchmark report | Field incident note |
|---|---|---|
| Batch window | 5 ms | Above 4 ms |
| p99 write latency | **6.2 ms** | **41.0 ms** |
| Readers | No concurrent analytical readers | Continuous dashboard readers |
| Checkpoints | PASSIVE, writer not blocked | Contention reported; mode not stated |

The benchmark's 5 ms window falls within the incident's "above 4 ms" range, yet the reported p99 latencies are far apart. The field note does not say which window above 4 ms was in use, so this may not be a like-for-like setting.

The difference in workload is a plausible explanation: readers were present in the incident and absent from the benchmark, and the note attributes the latency to checkpoint contention. These sources do not prove that this is the whole explanation. The field note gives no hardware, payload size, `synchronous` setting, checkpoint mode or throughput, so other differences cannot be ruled out.

Neither figure cancels the other. Each is a report about its own conditions.

## What the evidence does not tell you

- **Whether batching was worse than not batching in the incident.** The field note gives no unbatched baseline. Comparing its 41.0 ms with the benchmark's unbatched 18.4 ms would mix different environments.
- **What you get at 2 ms.** The note reports lower contention, but no p99 latency, and says throughput was not recorded. The benchmark did not report a 2 ms run.
- **Where the safe limit is.** "Above 4 ms" describes one incident. It is not shown to be a general SQLite threshold.
- **How latency was measured.** Neither source says whether p99 includes the time a write waits for its batch window. The benchmark also does not state the offered load or how fsync calls were counted.

## Deciding for your service

These are recommendations drawn from the evidence above, not measured results.

**If you have a single writer and no concurrent readers,** batching is worth trying. The benchmark's 5 ms window is a reasonable starting point. Confirm the gain on your own hardware and payloads.

**If readers run alongside writes,** treat batching as unproven until you have tested it under read load. A 2 ms window is a sensible candidate because it lowered contention in the incident, but it still needs measurement.

**Before shipping either way:**

- Compare unbatched (0 ms), 2 ms and 5 ms under the same conditions.
- Run your real readers, including peak dashboard refreshes or their equivalent.
- Record throughput and p99 write latency, measured from when the application submits a write to when its commit returns.
- Log checkpoint results and writer waits, so you can see whether latency rises with checkpoint contention.
- Run long enough to include the checkpoint and read-load patterns you see in production.
- Decide what happens to writes still waiting in a batch if the process crashes. Neither source tests this, and the incident's lack of data loss does not answer it.

## Sources

- Mira Solis, "SQLite WAL Write Batching Benchmark," Kestrel Systems, 2026-09-14 (`sources/benchmark-report.md`)
- Devon Park, "Field Incident Note: Telemetry Ingest Latency Spike," Northwind Telemetry, 2026-10-03 (`sources/field-incident-note.md`)

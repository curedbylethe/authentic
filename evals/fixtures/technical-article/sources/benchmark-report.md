# SQLite WAL Write Batching Benchmark

- Author: Mira Solis
- Organization: Kestrel Systems
- Date: 2026-09-14
- SQLite version: 3.46.1
- Host: 4 vCPU Linux VM, NVMe SSD, synchronous=NORMAL, journal_mode=WAL

## Results

| Mode | Batch window | Throughput | p99 write latency | fsync rate |
|---|---:|---:|---:|---:|
| Unbatched | 0 ms | 2,400 writes/sec | 18.4 ms | 2,400/sec |
| Batched | 5 ms | 19,800 writes/sec | 6.2 ms | 200/sec |

## Notes

- Single writer thread with no concurrent analytical readers.
- Payload size was fixed at 512 bytes per row.
- Checkpoint mode was PASSIVE and did not block the writer during the 10-minute run.

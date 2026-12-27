# Cutting Nightly Backup Restore Checks from 47 Minutes to 9 Minutes

We run nightly automated restore verification against encrypted PostgreSQL backups stored on an off-site S3-compatible bucket.

For six months the verification step averaged 47 minutes because it downloaded every full snapshot, decompressed it serially, and ran `pg_restore` against a cold container.

Two changes brought the run down to 9 minutes on the same 4-core host:

1. Compressing snapshots with `zstd --long=27` reduced the transfer size by 31% compared with gzip level 6.
2. Using `snapcheck` to verify page checksums and table row counts against a persistent standby template avoided rebuilding the base cluster each night.

We still run a full cold `pg_restore` once a week on Sundays because checksum checks alone do not catch application-level schema drift.

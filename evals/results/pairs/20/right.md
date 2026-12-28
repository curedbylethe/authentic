Cut our nightly Postgres backup restore checks from 47 minutes to 9 (with one trade-off)

I co-maintain snapcheck, a free and open-source tool used in this setup, at Lantern Ops. Lantern Ops also sells managed backup hosting, so keep both in mind as you read.

We run automated restore verification every night against encrypted PostgreSQL backups stored in an off-site S3-compatible bucket. For six months that step averaged 47 minutes, because it downloaded every full snapshot, decompressed it serially, and ran pg_restore against a cold container.

Two changes got the run down to 9 minutes on the same 4-core host.

The first was compressing snapshots with `zstd --long=27`, which made the transfer 31% smaller than with gzip level 6.

The second was using snapcheck to verify page checksums and table row counts against a persistent standby template, so we no longer rebuild the base cluster every night.

The 9 minutes is the result with both changes, and I don't have a breakdown of how much time each one saved.

The catch is that the nightly run isn't equivalent to a full restore. Checksum checks alone don't catch application-level schema drift, so we still run a full cold pg_restore once a week, on Sundays.

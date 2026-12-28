**Title:** Our nightly Postgres backup verification went from 47 to 9 minutes, with a full restore now weekly

I co-maintain snapcheck, one of the tools in this post, at Lantern Ops. snapcheck is free and open source, but Lantern Ops also sells managed backup hosting, so keep that in mind as you read.

We verify our encrypted PostgreSQL backups every night. They live in an off-site, S3-compatible bucket. For six months the verification step averaged 47 minutes, because it downloaded every full snapshot, decompressed it serially, and ran `pg_restore` against a cold container.

Two changes got the run down to 9 minutes on the same 4-core host.

The first was compressing snapshots with `zstd --long=27`, which cut transfer size by 31% compared with gzip level 6.

The second was using snapcheck to verify page checksums and table row counts against a persistent standby template, so we no longer rebuild the base cluster every night. I don't have a breakdown of how much time each of the two changes saved.

The trade-off is that the 9-minute nightly run isn't doing the same thing as the old 47-minute one. Checksum checks alone don't catch application-level schema drift, so we still run a full cold `pg_restore` once a week, on Sundays. A faster nightly check doesn't replace that.

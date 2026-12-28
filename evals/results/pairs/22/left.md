Title: Our nightly Postgres restore check went from 47 to 9 minutes, with a trade-off

I co-maintain snapcheck, a free and open-source tool used in this setup, at Lantern Ops. Lantern Ops also sells managed backup hosting, so keep that in mind as you read.

We run nightly automated restore verification against encrypted PostgreSQL backups stored in an off-site S3-compatible bucket. For six months it averaged 47 minutes, because it downloaded every full snapshot, decompressed it serially, and ran `pg_restore` against a cold container.

Two changes together brought the run down to 9 minutes on the same 4-core host.

The first was compressing snapshots with `zstd --long=27`, which made the transfer 31% smaller than with gzip level 6. That figure is about transfer size, not run time.

The second was using snapcheck to verify page checksums and table row counts against a persistent standby template, so we no longer rebuild the base cluster every night.

The catch is that the 9-minute nightly check isn't equivalent to a full restore. Checksum checks alone don't catch application-level schema drift, so we still run a full cold `pg_restore` once a week, on Sundays.

How are you handling restore verification for your own databases? I'm curious where you draw the line between quick nightly checks and full restores, and how often you run the full one.

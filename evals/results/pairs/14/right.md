Title: Our nightly PostgreSQL restore check went from 47 to 9 minutes, but we still do a weekly full restore

I'm a co-maintainer of snapcheck at Lantern Ops, and it's part of the setup described here. snapcheck is free and open source, and Lantern Ops also sells managed backup hosting.

We run automated restore verification every night against encrypted PostgreSQL backups in an off-site S3-compatible bucket. For six months the verification step averaged 47 minutes. It downloaded every full snapshot, decompressed it serially, and ran `pg_restore` against a cold container.

Two changes together got the run down to 9 minutes on the same 4-core host.

First, we compress snapshots with `zstd --long=27`, which reduced the transfer size by 31% compared with gzip level 6.

Second, we use snapcheck to verify page checksums and table row counts against a persistent standby template, so we no longer rebuild the base cluster every night.

The trade-off is that the 9-minute nightly run isn't doing the same work as the 47-minute one. Checksum checks alone don't catch application-level schema drift, so we still run a full cold `pg_restore` every Sunday.
If you verify your own backups, how do you split the work between quick nightly checks and full restores?

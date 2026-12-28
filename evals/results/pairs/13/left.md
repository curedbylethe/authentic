# Caching Schema Checks Without Hiding Drift

Caching the parsed JSON schema AST took our runs from 4.8 seconds cold to 0.6 seconds warm, but an incomplete cache key let stale ASTs survive two deploys: the resolver read a remote `$ref` target without hashing its bytes. Every build now records the resolved byte hash of each `$ref` target in the manifest, and fails if a remote file disappears or its hash changes.

## What changed

We cached the parsed JSON schema AST keyed by the SHA-256 hash of every input file — not by file modification time. Cold runs took 4.8 seconds; warm runs dropped to 0.6 seconds.

## Where the cache broke

One schema referenced an external `$ref` resolved at runtime. Because the resolver read the remote file without hashing its bytes, stale ASTs survived two deploys — an avoidable failure caused by our own incomplete key.

## Fix we kept

Every build now records the resolved byte hash of every `$ref` target in the manifest. If a remote file disappears or changes hash, the build fails loudly instead of serving a cached tree.

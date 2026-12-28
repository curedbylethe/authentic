# Caching Schema Checks Without Hiding Drift

Caching parsed JSON schema ASTs by content hash brought our schema checks from 4.8 seconds on cold runs to 0.6 seconds on warm ones, but the cache key must cover every `$ref` target to avoid hiding drift. Ours initially missed a remote file resolved at runtime, and stale ASTs survived two deploys. Each build now records the byte hash of every `$ref` target and fails if a remote file disappears or changes.

## What changed

We cached the parsed JSON schema AST keyed by the SHA-256 hash of every input file — not by file modification time. Cold runs took 4.8 seconds; warm runs dropped to 0.6 seconds.

## Where the cache broke

One schema referenced an external `$ref` resolved at runtime. Because the resolver read the remote file without hashing its bytes, stale ASTs survived two deploys — an avoidable failure caused by our own incomplete key.

## Fix we kept

Every build now records the resolved byte hash of every `$ref` target in the manifest. If a remote file disappears or changes hash, the build fails loudly instead of serving a cached tree.

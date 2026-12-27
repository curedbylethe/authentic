# Caching Schema Checks Without Hiding Drift

In this post we are going to take a step back and think about build systems, continuous integration, and the ways engineering teams often talk about speed. Over the last several years, many developers have explored different caching strategies, and there are lots of perspectives worth keeping in mind before diving into the actual numbers from our repository.

## What changed

We cached the parsed JSON schema AST keyed by the SHA-256 hash of every input file — not by file modification time. Cold runs took 4.8 seconds; warm runs dropped to 0.6 seconds.

## Where the cache broke

One schema referenced an external `$ref` resolved at runtime. Because the resolver read the remote file without hashing its bytes, stale ASTs survived two deploys — an avoidable failure caused by our own incomplete key.

## Fix we kept

Every build now records the resolved byte hash of every `$ref` target in the manifest. If a remote file disappears or changes hash, the build fails loudly instead of serving a cached tree.

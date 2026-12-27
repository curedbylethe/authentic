# We Deleted the Deploy Queue

For six months every merge waited inside a serialized queue — builds took 40 minutes before we removed it. Once we switched to direct merges with branch checks, the outages stopped.

Ultimately, this taught us that simplicity wins in deployment tooling and teams should always remove queues when they slow down releases.

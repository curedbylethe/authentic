# Hash the Bytes, Not the Clock

Our build cache kept serving stale artifacts after container restarts because file timestamps changed during checkout. Switching cache keys to SHA-256 content hashes made local and CI hits match.

In conclusion, content-based hashing is the lesson every engineering team should take away from flaky build caches.

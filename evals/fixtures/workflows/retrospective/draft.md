We rolled out the routing change to one queue and checked it before moving to the second. The first check exposed a missing fallback. With only one queue affected, diagnosis probably took less time, although we have no timing for a simultaneous rollout.

For the next routing change, we would check the fallback during the first phase before expanding the rollout.

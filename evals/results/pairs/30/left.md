# Retrospective: removing our deploy queue

We removed our deploy queue, and outages dropped afterward. That is an encouraging result — but it doesn't yet tell us why outages fell, or how much of the change came from removing the queue.

## Before the removal

Builds took 40 minutes **[to verify]**. That figure describes the starting conditions only — we don't have a comparable build time for the period after removal, so we can't say whether builds got faster.

## What changed

We removed the deploy queue. Outages dropped in the period that followed.

The order of events matters, but it isn't proof of cause — other changes to our systems, release habits or workload could also have affected the outage count.

## What we still need to establish

- **The reason for removal:** what problem was the queue causing, and what had it been meant to prevent?
- **The comparison:** which periods are we comparing, how do we count an outage, and did deploy volume change?
- **The mechanism:** how would removing the queue lead to fewer outages?
- **Other explanations:** what else changed around the same time?
- **The trade-offs:** did anything become harder or riskier without the queue?

## Where this leaves us

The drop in outages is worth investigating — and worth continuing to watch. Until we can answer the questions above, we should treat this as our experience after one change, not as evidence that removing a deploy queue will reduce outages elsewhere.

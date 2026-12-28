# Retrospective: Removing Our Deploy Queue

We removed our deploy queue, and outages dropped afterward. That is an encouraging result — but it does not yet tell us why outages fell, or how much of the change the removal explains.

## Before the removal

Builds took 40 minutes. That is the baseline condition we have on record for the period when the queue was still in place — it describes how long a build took, not how long a change waited in the queue or took to reach production.

## What changed

We removed the deploy queue. After that, outages dropped.

The order of events matters — the improvement followed the removal — but sequence alone does not establish cause. Other changes in tooling, release habits, traffic, or incident reporting could also affect the outage record. We have not ruled those in or out here.

## What we can take from it

The result counts against assuming that our deploy queue was necessary to keep outages down — they dropped without it. It does not show that deploy queues are harmful in general, or that another team should expect the same outcome.

## What to check next

- **Outages:** compare equivalent periods before and after the removal, using the same definition of an outage.
- **Other changes:** list what else changed around the same time.
- **Mechanism:** look at whether the size, frequency, or overlap of deployments changed, and whether any of that connects to the incidents we saw or stopped seeing.
- **Build time:** track it separately, so a 40-minute build is not mistaken for queue delay.

Until then, our conclusion is deliberately narrow — we removed the queue, and outages dropped afterward.

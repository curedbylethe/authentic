# Metrics storage backend decision

**For:** Platform Architecture Review
**Deciders:** VP Engineering and two Staff SREs
**Decide by:** 2027-01-31

## Decision needed

Select the metrics storage backend for the next 12 months.

Current load is 180,000 active time series. Retention today is 14 days, but alerting requires a 30-day lookback, so the current retention setting does not meet the requirement.

## Options

| Option | Monthly cost | 12 months at that rate | Main trade-off |
| --- | --- | --- | --- |
| A: VictoriaMetrics, single node on a dedicated VM | $640 (compute and block storage) | $7,680 | No automatic cross-AZ failover |
| B: ClickHouse, two-replica cluster | $1,420 (compute and replicated storage) | $17,040 | Higher schema and operational overhead for SREs |
| C: Managed vendor metrics tier | **Unknown** | **Unknown** | Lowest day-to-day operations burden, if pricing is acceptable |

The 12-month figures are the monthly costs multiplied by 12. They assume a flat rate and add nothing for migration, staff time or growth. At those rates, B costs $780 per month ($9,360 per year) more than A.

Option C's vendor egress and cardinality overage pricing has been pending since 2026-12-19. It cannot yet be compared with A or B on cost.

## What the choice turns on

- **Failover:** If automatic cross-AZ failover is required, A as described does not qualify.
- **Operations capacity:** B asks more of the SREs. C asks the least day to day, but its cost is unknown.
- **Cost:** A is cheaper than B on the known figures. Where C falls is unknown.

## Unresolved unknowns

- What are C's egress and cardinality overage charges, and what would C cost in total at our load?
- Is automatic cross-AZ failover a requirement?
- Would B's two replicas sit in separate zones and fail over automatically?
- Do the A and B costs cover 30-day retention at 180,000 active series?
- How much load growth should each option absorb over the 12 months?
- How much SRE time would A and B each take to run?
- What would migration and later reversal cost for each option, and how long would migration take?

## Requested next step

No backend is recommended yet. We ask the Review to:

1. Decide whether automatic cross-AZ failover is required.
2. Assign an owner to obtain C's pricing and another to answer the remaining questions on A and B.
3. Set 2027-01-15 as a proposed checkpoint for those answers.
4. Make the selection by 2027-01-31. If C's pricing is still missing, decide whether to choose between A and B without it.

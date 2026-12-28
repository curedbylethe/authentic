# Decision Proposal: 12-Month Metrics Storage Backend

## Decision needed

Select a metrics storage backend for the next 12 months **before 2027-01-31**.

**Decision maker:** Platform Architecture Review (VP Engineering and two Staff SREs).

## Current position

- 180,000 active time series
- 14-day retention today
- 30-day alert lookback required, which is 16 days more than current retention

## Options

| Option | Known monthly cost | 12 months at that rate | Main trade-off |
|---|---|---|---|
| **A:** VictoriaMetrics, single node on a dedicated VM | $640 (compute and block storage) | $7,680 | No automatic cross-AZ failover |
| **B:** ClickHouse, two-replica cluster | $1,420 (compute and replicated storage) | $17,040 | Higher schema and operational overhead for SREs |
| **C:** Managed vendor metrics tier | **UNKNOWN** | **UNKNOWN** | Lowest day-to-day operations burden, if pricing is acceptable |

The 12-month figures are the monthly costs multiplied by 12. They assume flat rates and exclude staff time and migration.

**Option C cost:** vendor egress and cardinality overage pricing has been pending since 2026-12-19. No estimate is given.

## Trade-offs

- **A vs. B:** A costs $780 per month less ($9,360 over 12 months) on the known costs. It has no automatic cross-AZ failover, and B carries more SRE work.
- **C vs. self-hosted:** C offers the lowest operations burden, but its cost cannot yet be compared with A or B.

## Unresolved unknowns

1. **Option C pricing:** egress and cardinality overage charges.
2. **Availability requirement:** the notes do not say whether automatic cross-AZ failover is mandatory, or what outage and data loss are tolerable.
3. **Capacity and retention:** the notes do not show that the A or B costs are sized for 180,000 series and at least 30 days of data, or for growth.
4. **Effort:** SRE operating time and migration effort are not quantified for any option.
5. **Meaning of "12-month":** confirm whether this is the planning period only or also a data retention requirement. A 12-month retention requirement could change sizing and cost.

## Proposed next steps

The recommendation below is a proposed judgment and has not been agreed.

**Do not select C until its pricing is received. Treat A as the provisional lower-cost choice, on condition that the Review accepts manual recovery across AZs and sizing is confirmed.** If automatic cross-AZ failover is mandatory, A as described does not qualify; evaluate B, and C once its pricing and failover capability are known.

Before the decision date:

- Follow up with the vendor on pricing and set a response cutoff that leaves time for review.
- Have the Review state the availability and retention requirements.
- Confirm sizing for A and B.
- If C's pricing has not arrived by the cutoff, decide between A and B and record that C was not evaluated on cost.

# Proposal: 12-month metrics storage backend

**Decider:** Platform Architecture Review (VP Engineering and two Staff SREs)
**Decision deadline:** before 2027-01-31

## Decision needed

Select the metrics storage backend for the next 12 months.

Current load is 180,000 active time series with 14-day retention. Alerting requires a 30-day lookback, which 14 days of retention does not cover.

## Recommendation

Choose **Option A (VictoriaMetrics single-node)** if the Review can accept no automatic cross-AZ failover. It has the lower of the two known monthly costs.

If automatic cross-AZ failover is required, do not choose A. Evaluate Option B, after confirming that its design provides that failover, or Option C once its price and failover behavior are known.

This recommendation is provisional. Option C could change it, and its cost is unknown.

## Options

| | A: VictoriaMetrics single-node, dedicated VM | B: ClickHouse two-replica cluster | C: Managed vendor metrics tier |
| --- | --- | --- | --- |
| **Known monthly cost** | $640 (compute and block storage) | $1,420 (compute and replicated storage) | **UNKNOWN**: vendor egress and cardinality overage pricing pending since 2026-12-19 |
| **12 × monthly cost** | $7,680 | $17,040 | **UNKNOWN** |
| **Operations** | Not assessed beyond the failover limitation | Higher schema and operational overhead for SREs | Lowest day-to-day burden, if pricing is acceptable |
| **Main trade-off** | No automatic cross-AZ failover | Higher cost and SRE overhead | Price cannot yet be compared |

The 12-month figures are simple multiplication and assume the monthly cost stays flat. On that basis, B costs $780 more than A each month, or $9,360 more over 12 months. These figures do not include migration or SRE time.

## Unresolved unknowns

These could change the choice:

1. **Option C price.** Vendor egress and cardinality overage pricing is **UNKNOWN**.
2. **Availability requirement.** Is automatic cross-AZ failover mandatory? What failover do B's two replicas and C actually provide?
3. **Retention and capacity.** How much retention must the new backend hold? Do the A and B costs cover it, and at least the 30-day lookback, at 180,000 series with expected growth?

These are also **UNKNOWN** and needed for a full comparison:

- Migration effort and cost for each option, including whether existing data must be moved
- Ongoing SRE time for each option
- Effort and cost to reverse the choice or switch backends later

## Requested actions

1. **Now:** the Review states whether automatic cross-AZ failover is required.
2. **Proposed by 2027-01-15:** obtain Option C pricing, and confirm sizing and failover behavior for the options still under consideration. Owners: [UNASSIGNED].
3. **Before 2027-01-31:** the Review selects A, B or C. If Option C pricing is still unknown, decide between A and B, or explicitly accept the risk of missing the deadline while waiting.

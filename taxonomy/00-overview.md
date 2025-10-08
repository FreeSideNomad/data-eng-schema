---
version: 0.1.0
status: draft
owners: [data-platform-team]
last_updated: 2025-10-08
source_of_truth: /taxonomy/00-overview.md
---

# Taxonomy Overview

## Purpose

The **Data Engineering Taxonomy** is a curated catalog of proven patterns and anti-patterns for building reliable, scalable, and maintainable data systems. It serves as:

1. **Shared Vocabulary**: A common language for engineers, architects, and governance teams to discuss design decisions.
2. **Design Reference**: A practical guide for selecting appropriate patterns based on context, tradeoffs, and requirements.
3. **Quality Foundation**: A basis for conformance rules that automatically check for best practices and flag anti-patterns.
4. **Onboarding Resource**: A learning path for new engineers to understand *why* systems are architected a certain way.

## Structure

The taxonomy is organized into the following categories:

### `/taxonomy/patterns/`

#### Core Patterns (`/core/`)
Foundational patterns and traits that apply across the data lifecycle:
- Idempotency, retryability
- Watermarking, late-arrival handling
- Deduplication, merge/upsert
- Schema enforcement, contract evolution
- Lineage capture
- Backfill and replay strategies

#### Ingestion Patterns (`/ingestion/`)
Patterns for bringing data into the system:
- File drop micro-batch
- Streaming ingest (Kafka, Kinesis, Pub/Sub)
- API pull (polling, pagination)
- Webhook sink
- Change Data Capture (CDC): outbox, log-based, change tables
- Multi-region ingest, edge batching

#### Transformation Patterns (`/transformation/`)
Patterns for processing and enriching data:
- Map, filter, project
- Joins: broadcast, bucketed, temporal
- Windowed aggregation
- Slowly Changing Dimensions (SCD1, SCD2, SCD6)
- Upsert/merge logic
- GDPR erasure (right to be forgotten)
- Debug sampling

#### Storage Patterns (`/storage/`)
Patterns for organizing and maintaining data at rest:
- Medallion architecture (bronze/silver/gold)
- Lakehouse table formats (Delta, Iceberg, Hudi)
- Partitioning strategies (time, hash, range)
- Z-order, clustering, bucketing
- Compaction, vacuuming, optimization
- Time-travel and snapshot export

#### Serving Patterns (`/serving/`)
Patterns for exposing data to consumers:
- Dimensional data marts (star/snowflake schema)
- Feature store materialization
- Search index sync (Elasticsearch, OpenSearch)
- CQRS read models
- Near-real-time BI aggregates
- API façade over lakehouse

#### Governance Patterns (`/governance/`)
Patterns for managing data lifecycle, access, and compliance:
- Data contracts (schema, SLA, ownership)
- Schema evolution policies
- Catalog registration and discovery
- Access tiers and row-level security
- Retention policies (TTL, archival, deletion)
- PII classification and masking
- Purpose-based access control

#### Observability Patterns (`/observability/`)
Patterns for monitoring data health and lineage:
- Freshness checks (data age, staleness alerts)
- Completeness checks (row count, null rate)
- Drift detection (schema, distribution)
- Anomaly detection (volume spikes, latency)
- Lineage capture and visualization
- Data SLAs and SLOs
- Lineage completeness metrics

#### Reliability Patterns (`/reliability/`)
Patterns for ensuring correctness and fault tolerance:
- Idempotent writes
- Exactly-once semantics (via transactions, deduplication)
- Backfill and replay orchestration
- Poison-pill handling and dead-letter queues (DLQ)
- Circuit breakers and backpressure
- Graceful degradation
- Transactional sinks

#### Cost Optimization Patterns (`/cost/`)
Patterns for reducing infrastructure and operational costs:
- Storage tiering (hot/warm/cold/archive)
- Sampling and sketching
- Cache-before-compute
- Spot instances and fleet strategies
- Auto-stop/auto-resume
- Workload rightsizing

### `/taxonomy/anti-patterns/`

Documented anti-patterns to avoid:
- **Dual Writes**: Writing to multiple datastores without coordination (leads to inconsistency).
- **Schema-on-Read Everywhere**: No upfront schema enforcement, causing downstream breakage.
- **Global Mutable Table**: Single massive table updated in place, leading to contention and corruption.
- **No Dead-Letter Queue**: Failed records silently dropped, no recovery path.
- **Silent Drift**: Schema or distribution changes without alerts or versioning.
- **Schema-on-Write Everywhere**: Over-rigid schemas preventing agile exploration.
- **Single Giant Silver Table**: All cleaned data in one denormalized table, causing query inefficiency.
- **Missing Compaction**: Small files accumulate, degrading query performance.

## Pattern File Structure

Each pattern is defined in a YAML file with the following fields:

```yaml
uid: pat-{kebab-name}
name: Human-Readable Name
category: [ingestion|transformation|storage|serving|governance|observability|reliability|cost]
version: 0.1.0
status: draft|review|final

intent: One-sentence summary of what the pattern achieves.

context: When and where this pattern is applicable.

problem: The specific challenge this pattern addresses.

forces: Constraints, tradeoffs, and considerations that shape the solution.

solution: The core approach and mechanism.

structure: Key components and their relationships (may reference diagrams).

consequences:
  benefits: [List of advantages]
  drawbacks: [List of limitations or costs]

applicability:
  use_when: [Conditions that favor this pattern]
  avoid_when: [Conditions that make this pattern unsuitable]

tradeoffs: [Explicit tradeoffs (e.g., latency vs. cost, consistency vs. availability)]

required_traits: [UIDs of traits that must be present, e.g., pat-idempotent]

must_have_checks: [UIDs of checks that should be enforced, e.g., chk-freshness]

metrics_to_watch: [Suggested observability metrics]

known_uses:
  - context: Real-world scenario
    outcome: Result or lesson learned

related_patterns:
  - uid: pat-other-pattern
    relationship: complements|conflicts|alternative

references:
  - title: Source or further reading
    url: https://example.com
```

## Contribution Rules

1. **Unique UID**: Every pattern must have a globally unique `uid` in format `pat-{kebab-name}`.
2. **Template Adherence**: Use `/taxonomy/patterns/_template.yaml` as the starting point.
3. **Cross-References**: Link related patterns by UID; verify links resolve.
4. **Version & Status**: Increment version on changes; mark status as `draft`, `review`, or `final`.
5. **Examples**: Provide at least one `known_uses` entry with realistic context.
6. **Review**: All new patterns require approval via RFC process (see `/docs/40-governance-and-rfc.md`).

## Using the Taxonomy

### As a Design Reference
Browse patterns by category or search by keyword in `/taxonomy/02-taxonomy-index.yaml`. Read the `applicability` section to determine fit.

### In Logical Models
Reference patterns in the `uses_patterns` field of pipeline stages:
```yaml
stages:
  - id: stg-ingest-orders
    uses_patterns:
      - pat-cdc-outbox
      - pat-idempotent
```

### In Conformance Rules
Patterns can trigger additional checks. For example, if `pat-exactly-once` is used, conformance rules may require proof of idempotency or transactional sinks.

### For Onboarding
New engineers should:
1. Read `/taxonomy/01-glossary.md` for term definitions.
2. Browse patterns in their area of focus (e.g., `/ingestion/` for pipeline developers).
3. Review examples in `/model/examples/` to see patterns in context.

---

**Next**: See `/taxonomy/01-glossary.md` for precise definitions of core terms, and `/taxonomy/02-taxonomy-index.yaml` for the full pattern catalog.

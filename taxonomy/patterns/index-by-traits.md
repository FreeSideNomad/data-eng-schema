---
version: 0.2.0
status: draft
owners: [data-platform-team]
last_updated: 2025-10-09
---

# Pattern Index by Traits

This document organizes data engineering patterns by their key traits and characteristics, making it easy to find patterns that exhibit specific behaviors or properties.

## Table of Contents

- [Idempotent Patterns](#idempotent-patterns)
- [Retryable Patterns](#retryable-patterns)
- [Stateful Patterns](#stateful-patterns)
- [Timestamped Patterns](#timestamped-patterns)
- [Versioned Patterns](#versioned-patterns)
- [Observable Patterns](#observable-patterns)
- [Scalable Patterns](#scalable-patterns)
- [Transactional Patterns](#transactional-patterns)
- [Streaming Patterns](#streaming-patterns)
- [Event-Driven Patterns](#event-driven-patterns)
- [Low-Latency Patterns](#low-latency-patterns)

---

## Idempotent Patterns

Patterns that produce the same result regardless of how many times they are executed with the same inputs.

| Pattern UID | Name | Category | Maturity |
|-------------|------|----------|----------|
| pat-idempotent | Idempotent Operations | Core | Foundational |
| pat-deduplication | Deduplication | Core | Foundational |
| pat-merge-upsert | Merge/Upsert | Core | Foundational |
| pat-file-drop-microbatch | File Drop Micro-Batch | Ingestion | Foundational |
| pat-scd-type1 | SCD Type 1 | Transformation | Foundational |
| pat-scd-type2 | SCD Type 2 | Transformation | Intermediate |
| pat-exactly-once | Exactly-Once Semantics | Reliability | Advanced |
| pat-exactly-once-transactional-sinks | Exactly-Once Transactional Sinks | Reliability | Advanced |

**Use Cases**:
- Retry-safe operations
- Crash recovery scenarios
- Distributed processing with potential duplicates
- Ensuring data consistency across failures

---

## Retryable Patterns

Patterns designed to be safely retried on failure without causing inconsistencies.

| Pattern UID | Name | Category | Maturity |
|-------------|------|----------|----------|
| pat-retryable | Retryable Operations | Core | Foundational |
| pat-idempotent | Idempotent Operations | Core | Foundational |
| pat-circuit-breaker | Circuit Breaker | Reliability | Intermediate |
| pat-circuit-breaker-data-pipelines | Circuit Breaker for Data Pipelines | Reliability | Advanced |
| pat-dlq | Dead-Letter Queue | Reliability | Foundational |
| pat-poison-pill-handling | Poison Pill Handling | Reliability | Intermediate |
| pat-replay-backfill | Replay and Backfill | Core | Intermediate |

**Use Cases**:
- Transient failure handling
- Network interruption recovery
- Downstream system unavailability
- Rate limiting scenarios

---

## Stateful Patterns

Patterns that maintain state across processing steps or time windows.

| Pattern UID | Name | Category | Maturity |
|-------------|------|----------|----------|
| pat-watermarking | Watermarking | Core | Advanced |
| pat-late-arrival-handling | Late Arrival Handling | Core | Advanced |
| pat-windowed-aggregation | Windowed Aggregation | Transformation | Intermediate |
| pat-scd-type2 | SCD Type 2 | Transformation | Intermediate |
| pat-scd-type6 | SCD Type 6 | Transformation | Advanced |
| pat-temporal-joins | Temporal Joins | Transformation | Advanced |
| pat-change-data-joins | Change Data Capture Joins | Transformation | Advanced |
| pat-feature-store-materialization | Feature Store Materialization | Serving | Advanced |
| pat-time-travel | Time-Travel Queries | Storage | Intermediate |

**Use Cases**:
- Streaming aggregations
- Slowly changing dimensions
- Point-in-time correctness
- Historical state reconstruction
- Windowed operations

---

## Timestamped Patterns

Patterns that rely on event time or processing time semantics for correctness.

| Pattern UID | Name | Category | Maturity |
|-------------|------|----------|----------|
| pat-watermarking | Watermarking | Core | Advanced |
| pat-late-arrival-handling | Late Arrival Handling | Core | Advanced |
| pat-windowed-aggregation | Windowed Aggregation | Transformation | Intermediate |
| pat-temporal-joins | Temporal Joins | Transformation | Advanced |
| pat-scd-type2 | SCD Type 2 | Transformation | Intermediate |
| pat-time-travel | Time-Travel Queries | Storage | Intermediate |
| pat-snapshot-export | Snapshot Export for Archival | Storage | Advanced |
| pat-cdc-log-based | Log-Based CDC | Ingestion | Advanced |
| pat-outbox-cdc | Outbox Pattern for CDC | Core | Advanced |

**Use Cases**:
- Event-time processing
- Out-of-order event handling
- Historical analysis
- Point-in-time joins
- Audit trails

---

## Versioned Patterns

Patterns that support versioning of schemas, data, or configurations.

| Pattern UID | Name | Category | Maturity |
|-------------|------|----------|----------|
| pat-schema-enforcement | Schema Enforcement | Core | Foundational |
| pat-contract-evolution | Contract Evolution | Core | Intermediate |
| pat-schema-evolution-policy | Schema Evolution Policy | Governance | Intermediate |
| pat-time-travel | Time-Travel Queries | Storage | Intermediate |
| pat-snapshot-export | Snapshot Export for Archival | Storage | Advanced |
| pat-scd-type2 | SCD Type 2 | Transformation | Intermediate |
| pat-contract-testing | Contract Testing | Core | Intermediate |
| pat-data-contract | Data Contract | Governance | Foundational |

**Use Cases**:
- Schema evolution management
- Backward/forward compatibility
- Data versioning
- Contract-based development
- Rollback scenarios

---

## Observable Patterns

Patterns that provide visibility into pipeline health, data quality, and operational metrics.

| Pattern UID | Name | Category | Maturity |
|-------------|------|----------|----------|
| pat-lineage-capture | Lineage Capture | Core | Intermediate |
| pat-quality-checks-defaults | Quality Checks Defaults | Core | Foundational |
| pat-freshness-check | Freshness Check | Observability | Foundational |
| pat-completeness-check | Completeness Check | Observability | Foundational |
| pat-drift-detection | Drift Detection | Observability | Intermediate |
| pat-anomaly-detection | Anomaly Detection | Observability | Advanced |
| pat-lineage-visualization | Lineage Visualization | Observability | Intermediate |
| pat-data-sla-slo | Data SLA/SLO Management | Observability | Advanced |
| pat-lineage-completeness-metric | Lineage Completeness Metric | Observability | Advanced |
| pat-debug-sampling | Debug Sampling | Transformation | Intermediate |

**Use Cases**:
- Data quality monitoring
- Pipeline health checks
- Debugging and troubleshooting
- SLA enforcement
- Impact analysis

---

## Scalable Patterns

Patterns designed to handle high-volume data processing efficiently.

| Pattern UID | Name | Category | Maturity |
|-------------|------|----------|----------|
| pat-partitioning-strategies | Partitioning Strategies | Core | Foundational |
| pat-compaction | Compaction | Core | Foundational |
| pat-streaming-ingest | Streaming Ingest | Ingestion | Intermediate |
| pat-join-broadcast | Broadcast Join | Transformation | Intermediate |
| pat-join-bucketed | Bucketed Join | Transformation | Advanced |
| pat-zorder-clustering | Z-Order and Clustering | Storage | Intermediate |
| pat-multi-region-ingest | Multi-Region Ingestion | Ingestion | Advanced |
| pat-edge-batching | Edge Batching | Ingestion | Advanced |
| pat-backpressure-strategies | Backpressure Management Strategies | Ingestion | Advanced |
| pat-workload-rightsizing | Workload Rightsizing | Cost | Advanced |

**Use Cases**:
- Large-scale data processing
- High-throughput ingestion
- Distributed query optimization
- Resource efficiency
- Cost optimization at scale

---

## Transactional Patterns

Patterns that provide ACID guarantees or transactional semantics.

| Pattern UID | Name | Category | Maturity |
|-------------|------|----------|----------|
| pat-merge-upsert | Merge/Upsert | Core | Foundational |
| pat-outbox-cdc | Outbox Pattern for CDC | Core | Advanced |
| pat-exactly-once | Exactly-Once Semantics | Reliability | Advanced |
| pat-exactly-once-transactional-sinks | Exactly-Once Transactional Sinks | Reliability | Advanced |
| pat-delta-lake-maintenance | Delta Lake Maintenance | Storage | Intermediate |
| pat-iceberg-maintenance | Iceberg Maintenance | Storage | Intermediate |
| pat-hudi-maintenance | Hudi Maintenance | Storage | Intermediate |

**Use Cases**:
- ACID operations on data lakes
- Exactly-once processing guarantees
- Transactional CDC
- Atomic multi-table updates
- Consistent snapshot reads

---

## Streaming Patterns

Patterns specifically designed for real-time and streaming data processing.

| Pattern UID | Name | Category | Maturity |
|-------------|------|----------|----------|
| pat-watermarking | Watermarking | Core | Advanced |
| pat-late-arrival-handling | Late Arrival Handling | Core | Advanced |
| pat-streaming-ingest | Streaming Ingest | Ingestion | Intermediate |
| pat-windowed-aggregation | Windowed Aggregation | Transformation | Intermediate |
| pat-cdc-log-based | Log-Based CDC | Ingestion | Advanced |
| pat-backpressure-strategies | Backpressure Management Strategies | Ingestion | Advanced |
| pat-change-data-joins | Change Data Capture Joins | Transformation | Advanced |
| pat-near-realtime-bi-aggregates | Near-Real-Time BI Aggregates | Serving | Advanced |

**Use Cases**:
- Real-time analytics
- Stream processing
- Event-driven architectures
- Low-latency data delivery
- Continuous data pipelines

---

## Event-Driven Patterns

Patterns that respond to events or messages for pipeline orchestration.

| Pattern UID | Name | Category | Maturity |
|-------------|------|----------|----------|
| pat-webhook-sink | Webhook Sink | Ingestion | Intermediate |
| pat-cdc-log-based | Log-Based CDC | Ingestion | Advanced |
| pat-cdc-change-tables | Change Tables CDC | Ingestion | Intermediate |
| pat-outbox-cdc | Outbox Pattern for CDC | Core | Advanced |
| pat-streaming-ingest | Streaming Ingest | Ingestion | Intermediate |
| pat-dlq | Dead-Letter Queue | Reliability | Foundational |

**Use Cases**:
- Change data capture
- Event sourcing
- Microservices integration
- Push-based data delivery
- Reactive pipelines

---

## Low-Latency Patterns

Patterns optimized for minimal processing latency and fast data delivery.

| Pattern UID | Name | Category | Maturity |
|-------------|------|----------|----------|
| pat-cache-before-compute | Cache-Before-Compute | Cost | Intermediate |
| pat-feature-store-materialization | Feature Store Materialization | Serving | Advanced |
| pat-near-realtime-bi-aggregates | Near-Real-Time BI Aggregates | Serving | Advanced |
| pat-api-facade-lakehouse | API Façade over Lakehouse | Serving | Advanced |
| pat-cqrs-read-model | CQRS Read Model | Serving | Advanced |
| pat-join-broadcast | Broadcast Join | Transformation | Intermediate |

**Use Cases**:
- Real-time serving
- ML model inference
- Operational analytics
- Interactive queries
- API-based data access

---

## Cross-Reference: Pattern Traits Matrix

| Pattern UID | Idempotent | Retryable | Stateful | Timestamped | Versioned | Observable | Scalable | Transactional | Streaming | Low-Latency |
|-------------|------------|-----------|----------|-------------|-----------|------------|----------|---------------|-----------|-------------|
| pat-idempotent | ✓ | ✓ | - | - | - | - | - | - | - | - |
| pat-retryable | - | ✓ | - | - | - | - | - | - | - | - |
| pat-watermarking | - | - | ✓ | ✓ | - | - | - | - | ✓ | - |
| pat-deduplication | ✓ | - | - | - | - | - | - | - | - | - |
| pat-merge-upsert | ✓ | - | - | - | - | - | - | ✓ | - | - |
| pat-streaming-ingest | - | - | - | - | - | - | ✓ | - | ✓ | - |
| pat-windowed-aggregation | - | - | ✓ | ✓ | - | - | - | - | ✓ | - |
| pat-scd-type2 | ✓ | - | ✓ | ✓ | ✓ | - | - | - | - | - |
| pat-cdc-log-based | - | - | - | ✓ | - | - | - | - | ✓ | - |
| pat-exactly-once | ✓ | - | - | - | - | - | - | ✓ | - | - |
| pat-feature-store-materialization | - | - | ✓ | - | - | - | - | - | - | ✓ |
| pat-freshness-check | - | - | - | - | - | ✓ | - | - | - | - |
| pat-lineage-capture | - | - | - | - | - | ✓ | - | - | - | - |

## Usage Guidelines

### How to Use This Index

1. **Find Patterns by Trait**: Scan the trait sections to find patterns that exhibit the behavior you need
2. **Combine Traits**: Look for patterns that appear in multiple trait sections for complex requirements
3. **Check Maturity**: Consider the maturity level when selecting patterns for production use
4. **Review Cross-Reference**: Use the matrix to understand which patterns combine multiple desirable traits

### Common Trait Combinations

- **Robust Streaming**: Idempotent + Retryable + Timestamped + Stateful
  - Example: pat-watermarking, pat-late-arrival-handling

- **Production-Grade Batch**: Idempotent + Versioned + Observable + Scalable
  - Example: pat-merge-upsert, pat-partitioning-strategies

- **Real-Time Serving**: Low-Latency + Scalable + Observable
  - Example: pat-feature-store-materialization, pat-near-realtime-bi-aggregates

- **Data Quality**: Observable + Versioned + Timestamped
  - Example: pat-freshness-check, pat-drift-detection

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 0.1.0 | 2025-10-08 | Initial trait-based index |

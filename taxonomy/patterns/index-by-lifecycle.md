---
version: 0.2.0
status: draft
owners: [data-platform-team]
last_updated: 2025-10-09
---

# Pattern Index by Data Lifecycle Stage

This document organizes data engineering patterns by their position in the data lifecycle, from ingestion through transformation, storage, serving, and cross-cutting concerns.

## Table of Contents

- [Data Lifecycle Overview](#data-lifecycle-overview)
- [Ingestion Stage](#ingestion-stage)
- [Transformation Stage](#transformation-stage)
- [Storage Stage](#storage-stage)
- [Serving Stage](#serving-stage)
- [Cross-Cutting Patterns](#cross-cutting-patterns)
- [Lifecycle Flow Diagram](#lifecycle-flow-diagram)

---

## Data Lifecycle Overview

The data engineering lifecycle consists of several key stages, each with specific patterns and concerns:

```
Sources → Ingestion → Transformation → Storage → Serving → Consumption
            ↓             ↓              ↓          ↓
         [Bronze]     [Silver]       [Gold]    [Applications]
```

### Stage Definitions

- **Ingestion**: Collecting data from source systems into the data platform
- **Transformation**: Cleaning, enriching, and reshaping data for analytics
- **Storage**: Persisting and maintaining data with appropriate formats and structures
- **Serving**: Delivering data to consumers and applications
- **Cross-Cutting**: Patterns that span multiple stages (governance, observability, reliability, cost)

---

## Ingestion Stage
**From Source Systems to Bronze/Raw Layer**

### Pattern Summary

| Pattern UID | Name | Maturity | Mode | Use When |
|-------------|------|----------|------|----------|
| pat-file-drop-microbatch | File Drop Micro-Batch | Foundational | Batch | Files land in storage periodically |
| pat-streaming-ingest | Streaming Ingest | Intermediate | Streaming | Real-time data from message queues |
| pat-api-pull | API Pull | Foundational | Batch | Polling REST APIs for data |
| pat-webhook-sink | Webhook Sink | Intermediate | Event | Push-based data delivery |
| pat-cdc-log-based | Log-Based CDC | Advanced | Streaming | Database change capture via logs |
| pat-cdc-change-tables | Change Tables CDC | Intermediate | Batch/Stream | Database change capture via triggers |
| pat-multi-region-ingest | Multi-Region Ingestion | Advanced | Hybrid | Compliance requires regional processing |
| pat-edge-batching | Edge Batching | Advanced | Batch | IoT/edge devices with limited connectivity |
| pat-backpressure-strategies | Backpressure Management Strategies | Advanced | Streaming | High-volume streams with variable load |

### Ingestion Pattern Categories

#### Batch Ingestion
- **pat-file-drop-microbatch**: Scheduled file ingestion with micro-batching
- **pat-api-pull**: Periodic API polling with pagination
- **pat-edge-batching**: Batching at edge before transmission

#### Streaming Ingestion
- **pat-streaming-ingest**: Kafka/Kinesis/Pub/Sub continuous ingestion
- **pat-cdc-log-based**: Debezium-style transaction log capture
- **pat-backpressure-strategies**: Flow control for high-throughput streams

#### Event-Driven Ingestion
- **pat-webhook-sink**: HTTP webhook receivers
- **pat-cdc-change-tables**: Trigger-based change capture

#### Specialized Ingestion
- **pat-multi-region-ingest**: Geo-distributed ingestion with data sovereignty
- **pat-edge-batching**: IoT and mobile device data collection

### Typical Flow: Ingestion Stage

```
External Source
       ↓
[Pattern Selection]
       ↓
Raw Data Landing (Bronze)
       ↓
Metadata Enrichment
       ↓
Quality Gate
```

---

## Transformation Stage
**From Bronze/Raw to Silver/Gold Layers**

### Pattern Summary

| Pattern UID | Name | Maturity | Transform Type | Use When |
|-------------|------|----------|----------------|----------|
| pat-map-filter | Map and Filter | Foundational | Projection | Basic column selection and filtering |
| pat-join-broadcast | Broadcast Join | Intermediate | Join | Small dimension table joins |
| pat-join-bucketed | Bucketed Join | Advanced | Join | Large table equi-joins |
| pat-windowed-aggregation | Windowed Aggregation | Intermediate | Aggregation | Time-based streaming aggregations |
| pat-scd-type1 | SCD Type 1 | Foundational | Dimension | Overwrite without history |
| pat-scd-type2 | SCD Type 2 | Intermediate | Dimension | Track historical changes |
| pat-scd-type6 | SCD Type 6 | Advanced | Dimension | Hybrid current + historical |
| pat-gdpr-erase | GDPR Erasure | Advanced | Compliance | Right to be forgotten |
| pat-temporal-joins | Temporal Joins | Advanced | Join | Point-in-time joins with SCD |
| pat-debug-sampling | Debug Sampling | Intermediate | Sampling | Development and debugging |
| pat-change-data-joins | Change Data Capture Joins | Advanced | Join | Stream-to-stream CDC joins |

### Transformation Pattern Categories

#### Bronze → Silver (Cleaning & Standardization)
- **pat-map-filter**: Column selection and row filtering
- **pat-deduplication**: Remove duplicate records (from Core)
- **pat-schema-enforcement**: Apply consistent schemas (from Core)
- **pat-merge-upsert**: Upsert semantics for incremental updates (from Core)

#### Silver → Gold (Business Logic & Aggregation)
- **pat-join-broadcast**: Dimension enrichment
- **pat-join-bucketed**: Large-scale fact-to-fact joins
- **pat-windowed-aggregation**: Time-window metrics
- **pat-scd-type1**: Dimension overwrite
- **pat-scd-type2**: Dimension history tracking
- **pat-temporal-joins**: Point-in-time correct joins

#### Specialized Transformations
- **pat-gdpr-erase**: Compliance-driven deletions
- **pat-debug-sampling**: Representative data sampling
- **pat-change-data-joins**: Real-time stream joins

### Typical Flow: Transformation Stage

```
Bronze (Raw)
       ↓
[Cleaning & Validation]
       ↓
Silver (Cleansed)
       ↓
[Business Logic & Aggregation]
       ↓
Gold (Analytics-Ready)
```

### Medallion Architecture Integration

| Layer | Purpose | Common Patterns |
|-------|---------|-----------------|
| Bronze | Raw ingestion copy | pat-file-drop-microbatch, pat-streaming-ingest, pat-cdc-log-based |
| Silver | Cleaned, validated, deduplicated | pat-deduplication, pat-merge-upsert, pat-schema-enforcement, pat-map-filter |
| Gold | Business-level aggregations | pat-scd-type2, pat-dimensional-modeling, pat-windowed-aggregation, pat-temporal-joins |

---

## Storage Stage
**Persistence, Optimization, and Maintenance**

### Pattern Summary

| Pattern UID | Name | Maturity | Storage Format | Use When |
|-------------|------|----------|----------------|----------|
| pat-compaction | Compaction | Foundational | All | Many small files degrading performance |
| pat-partitioning-strategies | Partitioning Strategies | Foundational | All | Need query pruning |
| pat-delta-lake-maintenance | Delta Lake Maintenance | Intermediate | Delta | Using Delta Lake |
| pat-iceberg-maintenance | Iceberg Maintenance | Intermediate | Iceberg | Using Apache Iceberg |
| pat-hudi-maintenance | Hudi Maintenance | Intermediate | Hudi | Using Apache Hudi |
| pat-zorder-clustering | Z-Order and Clustering | Intermediate | All | Multi-column filter queries |
| pat-time-travel | Time-Travel Queries | Intermediate | Delta/Iceberg | Audit, rollback, or historical analysis |
| pat-vacuum-optimize-policies | Vacuum and Optimize Policies | Advanced | All | Automated maintenance needed |
| pat-snapshot-export | Snapshot Export for Archival | Advanced | All | Compliance archival requirements |
| pat-format-migration | Table Format Migration | Advanced | All | Migrating between formats |

### Storage Pattern Categories

#### File Organization
- **pat-compaction**: Small file consolidation
- **pat-partitioning-strategies**: Data partitioning for pruning
- **pat-zorder-clustering**: Multi-dimensional clustering

#### Format-Specific Maintenance
- **pat-delta-lake-maintenance**: OPTIMIZE, VACUUM for Delta
- **pat-iceberg-maintenance**: Expire snapshots, rewrite manifests
- **pat-hudi-maintenance**: Clustering, cleaner service

#### Advanced Storage Operations
- **pat-time-travel**: Query historical versions
- **pat-vacuum-optimize-policies**: Automated maintenance schedules
- **pat-snapshot-export**: Point-in-time exports
- **pat-format-migration**: Cross-format conversions

### Typical Flow: Storage Stage

```
Transformed Data
       ↓
[Write with Partitioning]
       ↓
Lakehouse Table
       ↓
[Maintenance Cycle]
  - Compaction
  - Optimize
  - Vacuum
  - Clustering
       ↓
Optimized Table
```

### Storage Optimization Lifecycle

```
Initial Write → Small Files Accumulate → Compaction → Z-Ordering → Vacuum Old Files
                                                            ↓
                                              Monitor Performance ← Query Patterns
```

---

## Serving Stage
**Delivering Data to Consumers**

### Pattern Summary

| Pattern UID | Name | Maturity | Serving Type | Use When |
|-------------|------|----------|--------------|----------|
| pat-dimensional-mart | Dimensional Data Mart | Foundational | BI/Analytics | Traditional BI tools |
| pat-feature-store-materialization | Feature Store Materialization | Advanced | ML | ML model training/serving |
| pat-search-index-sync | Search Index Sync | Intermediate | Search | Full-text search required |
| pat-cqrs-read-model | CQRS Read Model | Advanced | Operational | High-read operational queries |
| pat-near-realtime-bi-aggregates | Near-Real-Time BI Aggregates | Advanced | BI/Analytics | Real-time dashboards |
| pat-api-facade-lakehouse | API Façade over Lakehouse | Advanced | API | RESTful data access |

### Serving Pattern Categories

#### Analytics Serving
- **pat-dimensional-mart**: Star/snowflake schemas for BI
- **pat-near-realtime-bi-aggregates**: Streaming aggregates for dashboards
- **pat-dimensional-modeling**: Kimball-style dimensions (from Core)

#### ML Serving
- **pat-feature-store-materialization**: Online/offline feature stores

#### Operational Serving
- **pat-search-index-sync**: Elasticsearch/OpenSearch sync
- **pat-cqrs-read-model**: Denormalized read-optimized views
- **pat-api-facade-lakehouse**: API layer over lakehouse

### Typical Flow: Serving Stage

```
Gold Layer Data
       ↓
[Serving Pattern Selection]
       ↓
Specialized Serving Store
  - BI Tool
  - Feature Store
  - Search Index
  - API Gateway
       ↓
End Users / Applications
```

### Serving Architecture Patterns

#### Low-Latency Path
```
Streaming → Real-Time Aggregates → In-Memory Cache → API/Dashboard
```

#### Batch Analytics Path
```
Gold Tables → Dimensional Marts → BI Tools → Reports
```

#### ML Serving Path
```
Features (Offline) → Training → Model Registry
Features (Online) → Redis/DynamoDB → Real-Time Inference
```

---

## Cross-Cutting Patterns
**Patterns that Span Multiple Lifecycle Stages**

### Governance Patterns

| Pattern UID | Name | Applies To | Maturity |
|-------------|------|------------|----------|
| pat-data-contract | Data Contract | All Stages | Foundational |
| pat-schema-evolution-policy | Schema Evolution Policy | Ingestion, Transformation | Intermediate |
| pat-catalog-registration | Catalog Registration | All Stages | Foundational |
| pat-access-tiers | Access Tiers and Row-Level Security | Storage, Serving | Advanced |
| pat-retention-policy | Retention Policy | Storage | Foundational |
| pat-purpose-based-access-control | Purpose-Based Access Control | All Stages | Advanced |
| pat-differential-privacy-sketch | Differential Privacy | Transformation, Serving | Advanced |

### Observability Patterns

| Pattern UID | Name | Applies To | Maturity |
|-------------|------|------------|----------|
| pat-lineage-capture | Lineage Capture | All Stages | Intermediate |
| pat-quality-checks-defaults | Quality Checks Defaults | Ingestion, Transformation | Foundational |
| pat-freshness-check | Freshness Check | All Stages | Foundational |
| pat-completeness-check | Completeness Check | All Stages | Foundational |
| pat-drift-detection | Drift Detection | Transformation, Storage | Intermediate |
| pat-anomaly-detection | Anomaly Detection | All Stages | Advanced |
| pat-lineage-visualization | Lineage Visualization | All Stages | Intermediate |
| pat-data-sla-slo | Data SLA/SLO Management | All Stages | Advanced |
| pat-lineage-completeness-metric | Lineage Completeness Metric | All Stages | Advanced |

### Reliability Patterns

| Pattern UID | Name | Applies To | Maturity |
|-------------|------|------------|----------|
| pat-idempotent | Idempotent Operations | All Stages | Foundational |
| pat-retryable | Retryable Operations | All Stages | Foundational |
| pat-exactly-once | Exactly-Once Semantics | Ingestion, Transformation | Advanced |
| pat-dlq | Dead-Letter Queue | Ingestion, Transformation | Foundational |
| pat-poison-pill-handling | Poison Pill Handling | Ingestion, Transformation | Intermediate |
| pat-circuit-breaker | Circuit Breaker | All Stages | Intermediate |
| pat-exactly-once-transactional-sinks | Exactly-Once Transactional Sinks | Transformation, Storage | Advanced |
| pat-circuit-breaker-data-pipelines | Circuit Breaker for Data Pipelines | All Stages | Advanced |

### Cost Optimization Patterns

| Pattern UID | Name | Applies To | Maturity |
|-------------|------|------------|----------|
| pat-storage-tiering | Storage Tiering | Storage | Foundational |
| pat-sampling | Sampling | Transformation | Foundational |
| pat-cache-before-compute | Cache-Before-Compute | Transformation, Serving | Intermediate |
| pat-spot-fleet | Spot/Fleet Strategies | All Stages | Advanced |
| pat-workload-rightsizing | Workload Rightsizing | All Stages | Advanced |
| pat-auto-stop-resume | Auto-Stop/Auto-Resume | All Stages | Advanced |

### Core Architectural Patterns

| Pattern UID | Name | Applies To | Maturity |
|-------------|------|------------|----------|
| pat-medallion-lakehouse | Medallion Lakehouse Architecture | All Stages | Foundational |
| pat-batch-microbatch-continuum | Batch-Microbatch Continuum | Ingestion, Transformation | Foundational |
| pat-contract-testing | Contract Testing | Ingestion, Transformation | Intermediate |
| pat-contract-evolution | Contract Evolution | All Stages | Intermediate |
| pat-replay-backfill | Replay and Backfill | Transformation | Intermediate |
| pat-watermarking | Watermarking | Transformation | Advanced |
| pat-late-arrival-handling | Late Arrival Handling | Transformation | Advanced |
| pat-outbox-cdc | Outbox Pattern for CDC | Ingestion | Advanced |
| pat-merge-upsert | Merge/Upsert | Transformation, Storage | Foundational |
| pat-schema-enforcement | Schema Enforcement | Ingestion, Transformation | Foundational |
| pat-deduplication | Deduplication | Transformation | Foundational |

---

## Lifecycle Flow Diagram

### End-to-End Data Pipeline Pattern Progression

```
┌─────────────────────────────────────────────────────────────────────────┐
│                          SOURCE SYSTEMS                                  │
└─────────────────────────────────────────────────────────────────────────┘
                                   ↓
┌─────────────────────────────────────────────────────────────────────────┐
│                       INGESTION STAGE (Bronze)                          │
│  Patterns:                                                               │
│  • pat-cdc-log-based (real-time)                                        │
│  • pat-streaming-ingest (events)                                        │
│  • pat-file-drop-microbatch (files)                                     │
│  • pat-api-pull (APIs)                                                  │
│                                                                          │
│  Cross-Cutting:                                                          │
│  • pat-idempotent, pat-retryable, pat-dlq                               │
│  • pat-schema-enforcement                                                │
└─────────────────────────────────────────────────────────────────────────┘
                                   ↓
┌─────────────────────────────────────────────────────────────────────────┐
│                   TRANSFORMATION STAGE (Silver)                         │
│  Patterns:                                                               │
│  • pat-deduplication                                                     │
│  • pat-merge-upsert                                                      │
│  • pat-map-filter                                                        │
│  • pat-windowed-aggregation (streaming)                                 │
│                                                                          │
│  Cross-Cutting:                                                          │
│  • pat-quality-checks-defaults                                           │
│  • pat-lineage-capture                                                   │
└─────────────────────────────────────────────────────────────────────────┘
                                   ↓
┌─────────────────────────────────────────────────────────────────────────┐
│                   TRANSFORMATION STAGE (Gold)                           │
│  Patterns:                                                               │
│  • pat-scd-type2                                                         │
│  • pat-dimensional-modeling                                              │
│  • pat-temporal-joins                                                    │
│  • pat-join-broadcast                                                    │
│                                                                          │
│  Cross-Cutting:                                                          │
│  • pat-data-contract                                                     │
│  • pat-drift-detection                                                   │
└─────────────────────────────────────────────────────────────────────────┘
                                   ↓
┌─────────────────────────────────────────────────────────────────────────┐
│                        STORAGE STAGE                                    │
│  Patterns:                                                               │
│  • pat-partitioning-strategies                                           │
│  • pat-compaction                                                        │
│  • pat-delta-lake-maintenance                                            │
│  • pat-zorder-clustering                                                 │
│  • pat-time-travel                                                       │
│                                                                          │
│  Cross-Cutting:                                                          │
│  • pat-retention-policy                                                  │
│  • pat-storage-tiering                                                   │
│  • pat-vacuum-optimize-policies                                          │
└─────────────────────────────────────────────────────────────────────────┘
                                   ↓
┌─────────────────────────────────────────────────────────────────────────┐
│                        SERVING STAGE                                    │
│  Patterns:                                                               │
│  • pat-dimensional-mart (BI)                                             │
│  • pat-feature-store-materialization (ML)                                │
│  • pat-api-facade-lakehouse (APIs)                                       │
│  • pat-near-realtime-bi-aggregates (dashboards)                          │
│  • pat-search-index-sync (search)                                        │
│                                                                          │
│  Cross-Cutting:                                                          │
│  • pat-access-tiers                                                      │
│  • pat-cache-before-compute                                              │
│  • pat-data-sla-slo                                                      │
└─────────────────────────────────────────────────────────────────────────┘
                                   ↓
┌─────────────────────────────────────────────────────────────────────────┐
│                        CONSUMPTION LAYER                                │
│  • BI Tools & Dashboards                                                │
│  • ML Models & Applications                                             │
│  • APIs & Microservices                                                 │
│  • Search Engines                                                       │
└─────────────────────────────────────────────────────────────────────────┘
```

### Common Pattern Sequences

#### Real-Time Analytics Pipeline
```
pat-streaming-ingest → pat-windowed-aggregation → pat-near-realtime-bi-aggregates → Dashboard
         ↓                      ↓                            ↓
   pat-watermarking    pat-deduplication         pat-cache-before-compute
```

#### Batch Dimensional Warehouse
```
pat-file-drop-microbatch → pat-merge-upsert → pat-scd-type2 → pat-dimensional-mart → BI Tool
         ↓                         ↓                 ↓                  ↓
   pat-idempotent          pat-compaction    pat-partitioning-strategies  pat-access-tiers
```

#### ML Feature Store
```
pat-cdc-log-based → pat-windowed-aggregation → pat-feature-store-materialization → ML Model
         ↓                    ↓                              ↓
   pat-exactly-once    pat-temporal-joins          pat-freshness-check
```

#### Compliance-Focused Pipeline
```
pat-multi-region-ingest → pat-schema-enforcement → pat-gdpr-erase → pat-snapshot-export
         ↓                         ↓                      ↓                  ↓
   pat-lineage-capture    pat-access-tiers    pat-retention-policy  pat-differential-privacy-sketch
```

---

## Pattern Selection Guide by Stage

### Ingestion Stage Decision Tree

```
Is data real-time?
├─ YES → Is it database changes?
│        ├─ YES → pat-cdc-log-based (if transaction log available)
│        │        pat-cdc-change-tables (if triggers allowed)
│        └─ NO → pat-streaming-ingest (events from Kafka/Kinesis)
│                 pat-webhook-sink (HTTP push)
└─ NO → Is it file-based?
         ├─ YES → pat-file-drop-microbatch
         └─ NO → pat-api-pull (REST APIs)
```

### Transformation Stage Decision Tree

```
What is the transformation type?
├─ Simple projection/filtering → pat-map-filter
├─ Aggregation
│  ├─ Batch → Standard SQL aggregation
│  └─ Streaming → pat-windowed-aggregation
├─ Join
│  ├─ Small dimension → pat-join-broadcast
│  ├─ Large tables → pat-join-bucketed
│  └─ Point-in-time → pat-temporal-joins
└─ Dimension Management
   ├─ No history → pat-scd-type1
   ├─ Full history → pat-scd-type2
   └─ Hybrid → pat-scd-type6
```

### Storage Stage Decision Tree

```
What is the storage concern?
├─ Small files → pat-compaction
├─ Query performance
│  ├─ Single column filters → pat-partitioning-strategies
│  └─ Multiple column filters → pat-zorder-clustering
├─ Format maintenance
│  ├─ Delta Lake → pat-delta-lake-maintenance
│  ├─ Iceberg → pat-iceberg-maintenance
│  └─ Hudi → pat-hudi-maintenance
├─ Historical access → pat-time-travel
├─ Compliance archival → pat-snapshot-export
└─ Format change → pat-format-migration
```

### Serving Stage Decision Tree

```
Who are the consumers?
├─ BI Analysts
│  ├─ Real-time dashboards → pat-near-realtime-bi-aggregates
│  └─ Traditional reporting → pat-dimensional-mart
├─ ML Engineers → pat-feature-store-materialization
├─ Application Developers
│  ├─ Search functionality → pat-search-index-sync
│  ├─ Read-heavy operations → pat-cqrs-read-model
│  └─ API access → pat-api-facade-lakehouse
└─ Data Scientists → Direct query on Gold tables
```

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 0.1.0 | 2025-10-08 | Initial lifecycle-based index with flow diagrams |

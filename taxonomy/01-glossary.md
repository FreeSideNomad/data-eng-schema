---
version: 0.2.0
status: draft
owners: [data-platform-team]
last_updated: 2025-10-08
source_of_truth: /taxonomy/01-glossary.md
---

# Glossary — Data Engineering Taxonomy

Comprehensive, testable definitions for 75+ core concepts in data engineering patterns, logical models, and cross-cutting concerns.

---

## Navigation

**[A](#a)** | **[B](#b)** | **[C](#c)** | **[D](#d)** | **[E](#e)** | **[F](#f)** | **[G](#g)** | **[H](#h)** | **[I](#i)** | **[L](#l)** | **[M](#m)** | **[N](#n)** | **[O](#o)** | **[P](#p)** | **[Q](#q)** | **[R](#r)** | **[S](#s)** | **[T](#t)** | **[U](#u)** | **[V](#v)** | **[W](#w)** | **[Z](#z)**

---

## A

### Anti-Pattern

**Definition:** A commonly occurring solution that initially appears beneficial but leads to negative consequences such as technical debt, bugs, performance degradation, or maintenance burden.

**Examples:**
- Dual-write pattern (writing to two systems independently, risking inconsistency)
- Schema-on-read abuse (no validation at ingestion, causing downstream failures)
- Single giant silver table (monolithic table that violates domain boundaries)

**Context:** Contrasts with **pattern** (proven solution). Related to **technical debt**, **governance**, and **conformance rules**.

**Pattern References:** See `/taxonomy/anti-patterns/*.yaml` for catalog of 9+ anti-patterns.

**Model Schema:** Not directly modeled, but detected via conformance rules (`/model/checks/rules/*.yaml`).

---

### API Façade

**Definition:** A serving pattern that exposes lakehouse data via RESTful or GraphQL APIs, providing low-latency access to pre-aggregated or cached datasets.

**Examples:**
- Exposing gold-layer dimensional models via GraphQL for BI dashboards
- REST API serving feature store embeddings for ML inference
- Real-time query API over cached aggregates in Redis backed by Delta tables

**Context:** Related to **serving patterns**, **CQRS**, **dimensional mart**. Enables **near-real-time** access without direct lakehouse queries.

**Pattern References:** `pat-api-facade-lakehouse` (planned, Phase 4)

**Model Schema:** Modeled as a `serving` stage with `mode: api` in pipeline definitions.

---

### Append-Only

**Definition:** A storage strategy where records are only inserted (never updated in place), preserving complete historical state. All changes are represented as new inserts with timestamps or version markers.

**Examples:**
- Event log tables (click streams, audit logs)
- SCD Type 2 dimension tables (each change creates new row with effective dates)
- Immutable bronze layer in medallion architecture

**Context:** Related to **immutability**, **SCD Type 2**, **event sourcing**. Enables **time-travel** and **replay**.

**Pattern References:** `pat-medallion-lakehouse`, `pat-scd-type2` (implied in transformation patterns)

**Model Schema:** Specified via dataset `traits: [append-only]` or `mutation_policy: append`.

---

### Auto-Stop / Auto-Resume

**Definition:** A cost optimization pattern where compute clusters automatically shut down during inactivity and resume on demand, reducing idle resource costs.

**Examples:**
- Databricks clusters with auto-termination after 30 minutes of inactivity
- Snowflake warehouses with auto-suspend and auto-resume
- AWS Glue jobs that scale to zero between runs

**Context:** Related to **cost optimization**, **workload rightsizing**, **serverless**. Trades slight resume latency for significant cost savings.

**Pattern References:** `pat-auto-stop-resume` (planned, Phase 4)

**Model Schema:** Defined in `orchestration.runtime.auto_stop_minutes` and `x-vendor-specific` extensions.

---

## B

### Backfill

**Definition:** The process of reprocessing historical data (often after schema changes, bug fixes, or new transformation logic) to populate or correct downstream datasets.

**Examples:**
- Recomputing aggregates after fixing a calculation bug in transformation logic
- Populating a new feature column in gold layer by replaying bronze data
- Replaying 90 days of Kafka messages after adding deduplication logic

**Context:** Related to **replay**, **idempotency**, **time-travel**. Requires **idempotent** transforms to avoid data corruption.

**Pattern References:** `pat-replay-backfill`, `pat-idempotent`

**Model Schema:** Triggered via `orchestration.backfill_config` with start/end timestamps.

---

### Backpressure

**Definition:** A flow-control mechanism where downstream consumers signal upstream producers to slow or pause data delivery when capacity is exceeded, preventing resource exhaustion.

**Examples:**
- Kafka consumer pausing poll when processing buffer is full
- Flink job triggering backpressure when sink cannot keep up with source
- API rate limiting (429 responses) forcing upstream callers to retry with exponential backoff

**Context:** Related to **streaming**, **reliability**, **rate limiting**. Prevents cascading failures. See also **circuit breaker**.

**Pattern References:** `pat-backpressure-strategies` (planned, Phase 4)

**Model Schema:** Configured in `stage.backpressure_config` for streaming pipelines.

---

### Batch

**Definition:** A mode of data processing where a fixed, bounded dataset (e.g., files, table snapshot) is processed in a single operation with a defined start and end.

**Examples:**
- Daily ETL job processing yesterday's transaction log files
- Weekly aggregation pipeline over full customer dimension snapshot
- Monthly report generation from data warehouse tables

**Context:** Contrasts with **streaming** (unbounded). Related to **micro-batch** (hybrid approach). See **batch-microbatch continuum**.

**Pattern References:** `pat-batch-microbatch-continuum`

**Model Schema:** Specified as `pipeline.mode: batch` with `schedule.cron` or `schedule.interval`.

---

### Bronze / Silver / Gold (Medallion Architecture)

**Definition:** A layered data architecture pattern organizing datasets by quality and refinement level:
- **Bronze**: Raw, unprocessed ingestion landing zone (schema-on-read, append-only)
- **Silver**: Cleaned, validated, deduplicated, conformed data (schema-enforced, business keys)
- **Gold**: Business-ready aggregates, dimensional models, or curated feature sets (optimized for consumption)

**Examples:**
- Bronze: Raw JSON from API dumps stored in S3 as-is
- Silver: Parsed, validated, deduplicated orders with standardized timestamps
- Gold: Daily sales aggregates by region and product category for BI dashboards

**Context:** Core **lakehouse** pattern. Related to **data quality**, **schema evolution**, **governance**. Often implemented with Delta/Iceberg/Hudi.

**Pattern References:** `pat-medallion-lakehouse`

**Model Schema:** Datasets tagged with `layer: bronze|silver|gold` and organized in `domains` with layer-specific quality checks.

---

## C

### CDC (Change Data Capture)

**Definition:** A technique for capturing and propagating row-level changes (inserts, updates, deletes) from source systems, typically via transaction logs (log-based CDC), outbox tables, or database triggers.

**Examples:**
- Debezium streaming MySQL binlog changes to Kafka
- AWS DMS capturing PostgreSQL WAL (write-ahead log) for incremental replication
- Application writing to outbox table, polled by CDC connector

**Context:** Related to **outbox pattern**, **exactly-once**, **incremental ingestion**. Enables **real-time** data propagation with low latency.

**Pattern References:** `pat-outbox-cdc`, `pat-cdc-log-based`

**Model Schema:** Modeled as `ingestion` stage with `cdc_config: {mode: log-based|outbox, watermark_column: ...}`.

---

### Check

**Definition:** A validation rule (assertion) applied to datasets or pipelines to verify quality, freshness, schema conformance, volume, or business invariants. Checks produce pass/fail results with severity (info/warning/error).

**Examples:**
- Freshness check: `orders_silver` must be updated within 15 minutes of `orders_bronze`
- Volume check: Daily row count must be within 10% of 7-day moving average
- Schema check: Column `customer_id` must be non-null and match UUID format

**Context:** Core component of **data quality**, **conformance**, **governance**. Related to **contracts**, **SLA/SLO**, **observability**.

**Pattern References:** `pat-quality-checks-defaults`, `pat-contract-testing`

**Model Schema:** Defined in `checks[]` array with `type`, `severity`, `params`, and `on_failure` actions.

---

### Checkpoint

**Definition:** A recoverable state snapshot in a streaming or batch pipeline, enabling exactly-once semantics, fault recovery, and incremental progress tracking.

**Examples:**
- Spark Structured Streaming checkpoint storing offsets and watermarks to S3
- Flink savepoint capturing operator state for version upgrades
- Kafka consumer offset commit after successful batch processing

**Context:** Related to **exactly-once**, **streaming**, **fault tolerance**, **idempotency**. Enables **replay** from last known good state.

**Pattern References:** `pat-exactly-once-transactional-sinks`, `pat-watermarking`

**Model Schema:** Configured in `stage.checkpoint_config: {location, interval_seconds}`.

---

### Circuit Breaker

**Definition:** A reliability pattern that prevents cascading failures by stopping requests to a failing downstream service after a threshold of failures, allowing time to recover.

**Examples:**
- API ingestion pausing after 5 consecutive 500 errors, retrying with exponential backoff
- Database connection pool limiting retries after repeated timeout failures
- Downstream pipeline stage halting upstream processing during sink outage

**Context:** Related to **backpressure**, **retryable**, **fault tolerance**, **observability**. Complements **DLQ** for poison pill handling.

**Pattern References:** `pat-circuit-breaker-data-pipelines` (planned, Phase 4)

**Model Schema:** Defined in `stage.circuit_breaker_config: {failure_threshold, timeout_seconds, reset_interval}`.

---

### Compaction

**Definition:** The process of merging small files or records into larger, more efficient structures to improve query performance, reduce metadata overhead, and optimize storage costs.

**Examples:**
- Delta Lake `OPTIMIZE` command consolidating 1000 small Parquet files into 10 large files
- Iceberg compaction rewriting manifests after many small incremental commits
- Hudi compaction merging log files into base Parquet files

**Context:** Essential for **lakehouse** formats after many small writes. Related to **partitioning**, **Z-order**, **vacuum**.

**Pattern References:** `pat-compaction`

**Model Schema:** Configured in `dataset.maintenance: {compaction_schedule, target_file_size_mb}`.

---

### Contract

**Definition:** A formal, versioned agreement between data producers and consumers specifying schema, SLA, ownership, evolution policy, and quality guarantees. Enforced at pipeline boundaries.

**Examples:**
- Producer commits: schema v2.1, 99.9% availability, <15min freshness, PII classification
- Consumer expects: backward-compatible schema changes, notification 7 days before breaking changes
- Contract test: Automated validation of schema and sample data against contract before deployment

**Context:** Core **governance** pattern. Related to **schema evolution**, **SLA/SLO**, **data quality**. Enables decoupled teams.

**Pattern References:** `pat-contract-testing`, `pat-contract-evolution`

**Model Schema:** Defined in `contracts[]` with `producer`, `consumer`, `schema_ref`, `sla`, `evolution_policy`.

---

### CQRS (Command Query Responsibility Segregation)

**Definition:** A pattern separating write models (optimized for transactional updates) from read models (optimized for queries and analytics), often materialized asynchronously.

**Examples:**
- Transactional database for writes, read-optimized dimensional mart for BI queries
- Event-sourced write model with materialized views for search and aggregation
- Operational Postgres database with real-time sync to read-optimized Elasticsearch index

**Context:** Related to **serving**, **dimensional modeling**, **materialized views**. Complements **event sourcing** and **CDC**.

**Pattern References:** `pat-cqrs-read-model`

**Model Schema:** Read models defined as `serving` stages with `source_dataset` from transactional write model.

---

## D

### Data Contract

**Definition:** See **Contract**. An explicit specification of dataset schema, quality guarantees, SLA, ownership, and evolution rules, versioned and enforced through automated testing.

**Examples:** (See Contract examples above)

**Context:** Synonym for **Contract**. Emphasizes producer-consumer agreement and enforcement.

**Pattern References:** `pat-contract-testing`, `pat-contract-evolution`

**Model Schema:** (See Contract schema above)

---

### Dataset

**Definition:** A logical or physical collection of data with a unique identifier (`ds-*`), schema, format, location, and lifecycle properties. Datasets are inputs/outputs of pipeline stages.

**Examples:**
- `ds-orders-bronze`: Raw JSON files in S3 (`s3://bronze/orders/`)
- `ds-customers-silver`: Delta table with validated, deduplicated customer records
- `ds-sales-aggregates-gold`: Parquet files with daily sales rollups by region

**Context:** Core entity in **logical model**. Organized within **domains**, consumed/produced by **pipelines**, validated by **checks**.

**Pattern References:** Referenced by all patterns; defined in model schema.

**Model Schema:** Defined as `datasets[]` with `uid`, `name`, `type`, `format`, `location`, `schema_ref`, `traits`, `checks`.

---

### Dead-Letter Queue (DLQ)

**Definition:** A separate queue, table, or storage location for records that fail processing after retries, enabling isolation, diagnosis, replay, and preventing main pipeline blockage.

**Examples:**
- Kafka DLQ topic for malformed JSON messages that fail schema validation
- S3 bucket for CSV files with parsing errors, flagged for manual review
- Database table storing failed transformation records with error messages and timestamps

**Context:** Critical for **reliability**, **fault tolerance**, **poison pill** handling. Related to **retryable**, **idempotent**.

**Pattern References:** `pat-dlq-pattern` (reliability patterns), `ant-no-dlq` (anti-pattern)

**Model Schema:** Configured in `stage.dlq_config: {destination, max_retries, on_failure: dlq}`.

---

### Debug Sampling

**Definition:** A transformation pattern that samples a subset of production data (e.g., 0.1% or specific user IDs) for testing, debugging, or performance analysis without processing full datasets.

**Examples:**
- Sample 1% of click events for end-to-end integration testing
- Route specific test user IDs to separate debug pipeline for troubleshooting
- Downsample high-volume metrics stream for local development

**Context:** Related to **transformation**, **testing**, **cost optimization**. Enables safe production debugging.

**Pattern References:** `pat-debug-sampling` (planned, Phase 4)

**Model Schema:** Defined as transform with `type: sample` and `params: {rate: 0.01, strategy: random|deterministic}`.

---

### Deduplication

**Definition:** Removing or identifying duplicate records based on a key (business key, hash, or UUID) to ensure exactly-once semantics or data quality.

**Examples:**
- Window-based dedup in streaming: keep first occurrence of `order_id` within 1-hour window
- Batch dedup: `SELECT DISTINCT ON (customer_id) ... ORDER BY updated_at DESC`
- Merge-based dedup in Delta: `MERGE ... WHEN MATCHED THEN UPDATE` with latest timestamp

**Context:** Essential for **exactly-once**, **data quality**, **SCD Type 1**. Related to **idempotent**, **merge/upsert**.

**Pattern References:** `pat-deduplication`

**Model Schema:** Defined as transform with `type: deduplicate` and `params: {key_columns, window, strategy}`.

---

### Delta (Delta Lake)

**Definition:** An open-source lakehouse table format (by Databricks) providing ACID transactions, schema evolution, time-travel, optimistic concurrency, and optimized query performance over Parquet files.

**Examples:**
- Delta table storing silver-layer customer records with update/delete support
- Time-travel query: `SELECT * FROM customers VERSION AS OF 42`
- Optimized table with Z-order clustering on `customer_id` and `region`

**Context:** One of three major **lakehouse** formats (**Delta**, **Iceberg**, **Hudi**). Supports **compaction**, **vacuum**, **merge/upsert**.

**Pattern References:** `pat-medallion-lakehouse`, `pat-compaction`, vendor-specific patterns in `x-delta` extensions

**Model Schema:** Specified as `dataset.format: delta` with `x-delta: {optimized_columns, vacuum_retention_hours}`.

---

### Differential Privacy

**Definition:** A governance pattern that adds controlled noise to aggregate queries to prevent re-identification of individuals while preserving statistical accuracy for analytics.

**Examples:**
- Adding Laplacian noise to user count aggregates before publishing
- Anonymizing geolocation data by rounding to grid cells with minimum user thresholds
- Synthetic data generation based on differentially private statistics

**Context:** Related to **governance**, **PII**, **compliance** (GDPR, CCPA). Advanced technique requiring statistical expertise.

**Pattern References:** `pat-differential-privacy-sketch` (planned, Phase 4)

**Model Schema:** Defined in `dataset.privacy_config: {method: differential, epsilon, delta}`.

---

### Domain

**Definition:** A logical grouping of pipelines, datasets, and services within a business capability or bounded context (e.g., `dom-payments`, `dom-inventory`, `dom-customer-360`).

**Examples:**
- `dom-payments`: All pipelines processing transactions, refunds, settlement
- `dom-marketing`: Customer segmentation, campaign analytics, attribution models
- `dom-fraud-detection`: Real-time scoring, investigation queues, model training

**Context:** Borrowed from **Domain-Driven Design**. Enables **data mesh** architecture with decentralized ownership. Related to **governance**, **contracts**.

**Pattern References:** Implied in governance and organizational patterns

**Model Schema:** Top-level entity in model: `domains[]` containing `pipelines[]` and `datasets[]`.

---

## E

### Edge Batching

**Definition:** An ingestion pattern that aggregates or batches data at edge locations (close to data sources) before transmitting to central processing, reducing network costs and latency.

**Examples:**
- IoT devices buffering sensor readings locally for 5 minutes before sending batch to cloud
- CDN edge functions aggregating click events before forwarding to Kafka
- Mobile apps collecting analytics locally and uploading in batches to reduce cellular data usage

**Context:** Related to **ingestion**, **cost optimization**, **IoT**, **streaming**. Balances latency vs. cost tradeoffs.

**Pattern References:** `pat-edge-batching` (planned, Phase 4)

**Model Schema:** Configured in `ingestion.edge_config: {batch_interval_seconds, batch_size_kb}`.

---

### Event Time

**Definition:** The timestamp embedded in a record indicating when the event occurred in the real world, as opposed to **processing time** (when the system processed it).

**Examples:**
- E-commerce order: `event_time: 2025-10-08T10:23:15Z` (when customer clicked "buy") vs. `processing_time: 2025-10-08T10:24:03Z` (when Kafka received it)
- IoT sensor: `event_time` is sensor's local timestamp; `processing_time` is cloud ingestion time
- Delayed event: `event_time` is 6 hours ago (late arrival), `processing_time` is now

**Context:** Critical for **streaming**, **windowing**, **watermarking**, **late arrival handling**. Ensures correct time-based aggregations.

**Pattern References:** `pat-watermarking`, `pat-late-arrival-handling`

**Model Schema:** Specified in `dataset.event_time_column` and `stage.watermark_config`.

---

### Exactly-Once

**Definition:** A guarantee that each record is processed and delivered exactly one time to the sink, despite failures or retries. Achieved via idempotent writes, transactional commits, or deduplication.

**Examples:**
- Kafka → Spark Structured Streaming → Delta with checkpointing (end-to-end exactly-once)
- Flink with transactional sinks (2-phase commit) to PostgreSQL
- Idempotent upsert: `MERGE` with business key ensures duplicates overwrite with same result

**Context:** Strongest processing guarantee (stronger than **at-least-once**, **at-most-once**). Related to **idempotent**, **checkpoint**, **deduplication**.

**Pattern References:** `pat-idempotent`, `pat-exactly-once-transactional-sinks` (planned)

**Model Schema:** Specified via `pipeline.guarantee: exactly-once` and `stage.traits: [idempotent]`.

---

## F

### Freshness

**Definition:** A measure of data recency, typically defined as the lag between event time and when data becomes queryable. Often expressed as a latency SLA (e.g., <15 minutes).

**Examples:**
- Freshness SLA: `orders_silver` must reflect events within 10 minutes of occurrence
- Freshness check: Alert if latest `updated_at` timestamp in table is >1 hour old
- Near-real-time dashboard requirement: Metrics refreshed every 5 minutes

**Context:** Key **observability** and **SLA/SLO** metric. Related to **checks**, **contracts**, **latency**. Monitored via freshness checks.

**Pattern References:** `pat-quality-checks-defaults` (includes freshness checks)

**Model Schema:** Defined in `checks[]` as `type: freshness` with `max_lag_minutes` and `severity`.

---

## G

### Governance

**Definition:** Policies, processes, and technical controls for managing data access, retention, classification (PII, confidential), lineage, compliance, and quality across the platform.

**Examples:**
- Retention policies: PII data deleted after 90 days, audit logs retained 7 years
- Access control: Only `pii-authorized` role can query `customers_pii` dataset
- Classification: All datasets tagged with sensitivity level (public, internal, confidential, restricted)

**Context:** Encompasses **compliance** (GDPR, SOC2), **data contracts**, **lineage**, **data quality**. Enforced via **conformance rules**.

**Pattern References:** All governance patterns in `/taxonomy/patterns/governance/*.yaml`

**Model Schema:** Defined in `governance: {retention_policy, access_tier, classification, owners}` per dataset/pipeline.

---

## H

### Hudi (Apache Hudi)

**Definition:** An open-source lakehouse table format providing incremental ingestion, record-level upserts/deletes, compaction, and time-travel over Parquet/ORC files. Optimized for CDC workloads.

**Examples:**
- Hudi MOR (Merge-On-Read) table with streaming CDC ingestion and compaction
- Incremental query: Read only records changed since last checkpoint
- Upsert pipeline updating existing records in-place with low latency

**Context:** One of three major **lakehouse** formats (**Delta**, **Iceberg**, **Hudi**). Strong for **CDC**, **upsert**, **incremental** workloads.

**Pattern References:** `pat-merge-upsert`, `pat-compaction`, vendor-specific in `x-hudi` extensions

**Model Schema:** Specified as `dataset.format: hudi` with `x-hudi: {table_type: COPY_ON_WRITE|MERGE_ON_READ, compaction_strategy}`.

---

## I

### Iceberg (Apache Iceberg)

**Definition:** An open-source lakehouse table format designed for large analytic datasets, with features for schema evolution, hidden partitioning, snapshot isolation, time-travel, and multi-engine support.

**Examples:**
- Iceberg table with partition evolution (change partitioning without rewriting data)
- Time-travel query: `SELECT * FROM sales FOR SYSTEM_TIME AS OF '2025-09-01'`
- Multi-engine access: Spark writes, Trino and Flink read the same Iceberg table

**Context:** One of three major **lakehouse** formats (**Delta**, **Iceberg**, **Hudi**). Strong for **schema evolution**, **multi-engine**, **large-scale** analytics.

**Pattern References:** `pat-schema-evolution`, `pat-snapshot-export` (planned), vendor-specific in `x-iceberg` extensions

**Model Schema:** Specified as `dataset.format: iceberg` with `x-iceberg: {snapshot_retention_days, partition_spec}`.

---

### Idempotent

**Definition:** A property where applying an operation multiple times produces the same result as applying it once. Critical for retry safety, exactly-once semantics, and fault tolerance.

**Examples:**
- SQL `MERGE`/`UPSERT` with business key (replaying produces same final state)
- `PUT /resource/123` in REST API (safe to retry)
- Writing to S3 with deterministic filename based on input hash (overwrite is safe)

**Context:** Core **reliability** trait. Related to **exactly-once**, **retryable**, **deduplication**. Enables safe **replay** and **backfill**.

**Pattern References:** `pat-idempotent` (foundational pattern)

**Model Schema:** Specified as `stage.traits: [idempotent]` or `transform.idempotent: true`.

---

### Ingestion

**Definition:** The process of bringing data from external sources (APIs, databases, files, streams, SaaS tools) into the data platform, typically landing in bronze layer.

**Examples:**
- Batch file ingestion: S3 bucket with daily CSV drops from third-party vendor
- Streaming ingestion: Kafka topic receiving real-time click events from web application
- API pull: Scheduled job fetching yesterday's records from Salesforce REST API

**Context:** First stage in **medallion architecture**. Related to **CDC**, **connectors**, **schema-on-read**. See ingestion patterns.

**Pattern References:** All patterns in `/taxonomy/patterns/ingestion/*.yaml`

**Model Schema:** Defined as first `stage` in pipeline with `type: ingestion` and `source_config`.

---

## L

### Lakehouse

**Definition:** A data architecture combining the scalability and low cost of data lakes (object storage like S3) with the reliability and performance of data warehouses (ACID transactions, indexing, schema enforcement).

**Examples:**
- Delta Lake on S3 with Databricks SQL for analytics
- Iceberg on GCS with Trino and Spark for multi-engine access
- Hudi on HDFS with Presto for interactive queries

**Context:** Supersedes **data lake** + **data warehouse** dichotomy. Enabled by open table formats: **Delta**, **Iceberg**, **Hudi**.

**Pattern References:** `pat-medallion-lakehouse` and all storage patterns

**Model Schema:** Architecture pattern; datasets specify `format: delta|iceberg|hudi` to indicate lakehouse table.

---

### Late Arrival

**Definition:** Records that arrive after their associated time window or partition has already been processed or closed, often due to network delays, clock skew, or out-of-order delivery.

**Examples:**
- Event with `event_time: 10:15` arrives at `processing_time: 11:30`, missing the 10:00-11:00 window
- Mobile app buffering events offline, uploading hours later when network reconnects
- Cross-region replication delay causing events to appear in wrong daily partition

**Context:** Challenge in **streaming** and **windowed aggregation**. Handled via **watermarking**, **allowed lateness**, and **late data tables**.

**Pattern References:** `pat-late-arrival-handling`, `pat-watermarking`

**Model Schema:** Configured in `stage.late_arrival_config: {allowed_lateness_minutes, late_data_dataset}`.

---

### Lineage

**Definition:** A directed graph showing the flow of data from sources through transformations, datasets, and pipelines to sinks. Used for impact analysis, debugging, compliance, and governance.

**Examples:**
- Table-level lineage: `orders_bronze` → `orders_silver` → `daily_sales_gold`
- Column-level lineage: `customers.email` → hash → `customers_anonymized.email_hash`
- Cross-system lineage: MySQL table → Debezium → Kafka → Spark → Delta → Tableau dashboard

**Context:** Critical for **governance**, **impact analysis**, **root cause analysis**. Related to **observability**, **data catalog**.

**Pattern References:** `pat-lineage-capture`

**Model Schema:** Captured in `lineage[]` with `source_dataset`, `transform_uid`, `target_dataset`, and column-level mappings.

---

### Lineage Completeness

**Definition:** An observability metric measuring the percentage of datasets and pipelines with documented, validated lineage. Indicates governance maturity.

**Examples:**
- Lineage completeness: 85% of gold datasets have end-to-end lineage to bronze sources
- Gap: 15% of pipelines missing lineage metadata due to legacy undocumented jobs
- Target SLO: 95% lineage completeness for all production pipelines by Q2

**Context:** **Governance** and **observability** metric. Related to **lineage**, **data catalog**, **compliance**.

**Pattern References:** `pat-lineage-completeness-metric` (planned, Phase 4)

**Model Schema:** Tracked in governance dashboards; computed from `lineage[]` coverage vs. total datasets.

---

## M

### Medallion Architecture

**Definition:** See **Bronze / Silver / Gold**.

---

### Merge / Upsert

**Definition:** An operation that inserts new records and updates existing records based on a key (business key or surrogate key). Combines INSERT and UPDATE in a single atomic operation.

**Examples:**
- SQL `MERGE INTO customers USING updates ON customers.id = updates.id WHEN MATCHED THEN UPDATE ...`
- Delta `MERGE` for SCD Type 1 (overwrite with latest)
- Hudi upsert for CDC: Insert new orders, update existing orders with status changes

**Context:** Core operation for **incremental ingestion**, **SCD Type 1**, **CDC**. Related to **idempotent**, **deduplication**.

**Pattern References:** `pat-merge-upsert`

**Model Schema:** Defined as transform with `type: merge` and `params: {merge_key, update_columns, insert_columns}`.

---

### Micro-Batch

**Definition:** A hybrid processing mode where small batches are processed frequently (e.g., every 30 seconds to 5 minutes), blending batch simplicity with near-real-time latency.

**Examples:**
- Spark Structured Streaming with 2-minute trigger intervals
- File drop ingestion checking for new files every 60 seconds
- API polling job fetching incremental updates every 5 minutes

**Context:** Middle ground between **batch** (daily) and **streaming** (continuous). Related to **batch-microbatch continuum**, **latency** tradeoffs.

**Pattern References:** `pat-batch-microbatch-continuum`, `pat-file-drop-microbatch`

**Model Schema:** Specified as `pipeline.mode: micro-batch` with `schedule.interval_seconds: 120`.

---

### Multi-Region Ingest

**Definition:** An ingestion pattern that collects data from sources in multiple geographic regions, often routing to regional staging before centralizing for global processing.

**Examples:**
- IoT sensors in EU, US, APAC sending telemetry to regional Kafka clusters, then replicated to central cluster
- Multi-region API endpoints writing to regional S3 buckets, consolidated via cross-region replication
- GDPR compliance: EU user data ingested and processed in EU region before aggregating globally

**Context:** Related to **ingestion**, **compliance**, **latency optimization**, **cost**. Balances data sovereignty vs. centralization.

**Pattern References:** `pat-multi-region-ingest` (planned, Phase 4)

**Model Schema:** Defined in `ingestion.region_config: {regions: [eu, us, apac], replication_strategy}`.

---

## N

### Near-Real-Time (NRT)

**Definition:** Data processing and serving with latency in the range of seconds to minutes (typically <5 minutes), as opposed to batch (hours/days) or true real-time (milliseconds).

**Examples:**
- BI dashboard refreshing every 2 minutes with latest sales metrics
- Fraud detection scoring transactions within 30 seconds of occurrence
- Recommendation system updating user profiles every 5 minutes

**Context:** Common for **micro-batch**, **streaming**, **serving** patterns. Balances freshness vs. cost/complexity tradeoffs.

**Pattern References:** `pat-near-realtime-bi-aggregates` (planned, Phase 4)

**Model Schema:** Implied by `pipeline.mode: micro-batch` or `streaming` with SLA `freshness.max_lag_minutes: 5`.

---

## O

### Orchestration

**Definition:** The coordination of pipeline execution, including scheduling, dependency management, retries, notifications, and monitoring. Typically implemented via DAG frameworks (Airflow, Prefect, Dagster).

**Examples:**
- Airflow DAG scheduling nightly ETL with dependencies: `ingest → transform → validate → publish`
- Prefect flow retrying failed tasks 3 times with exponential backoff
- Dagster sensor triggering pipeline when new S3 files arrive

**Context:** Core infrastructure concern. Related to **scheduling**, **dependencies**, **observability**, **reliability**.

**Pattern References:** Orchestration configs in all pipeline patterns

**Model Schema:** Defined in `orchestration: {tool, schedule, dependencies[], retries, notifications}`.

---

### Optimize

**Definition:** A maintenance operation (similar to **compaction**) that reorganizes table data for better query performance, typically combining small files, sorting data, or applying clustering.

**Examples:**
- Delta Lake `OPTIMIZE table ZORDER BY (region, date)`
- Iceberg `REWRITE DATA FILES` to consolidate small files
- Snowflake `ALTER TABLE ... CLUSTER BY (customer_id, order_date)`

**Context:** Related to **compaction**, **Z-order**, **partitioning**. Essential for lakehouse query performance after many incremental writes.

**Pattern References:** `pat-compaction`, `pat-vacuum-optimize-policies` (planned)

**Model Schema:** Configured in `dataset.maintenance: {optimize_schedule, cluster_columns}`.

---

### Outbox Pattern

**Definition:** A CDC technique where application code writes business entities and an outbox record in the same local database transaction. The outbox is then polled or streamed to external systems, ensuring transactional consistency.

**Examples:**
- Order service writes `orders` table and `outbox` table in same Postgres transaction; Debezium streams outbox to Kafka
- Payment service publishes events to outbox; CDC connector guarantees exactly-once delivery to downstream consumers
- Avoids dual-write problem (writing to database and Kafka independently, risking inconsistency)

**Context:** Solves **dual-write anti-pattern**. Related to **CDC**, **exactly-once**, **transactional guarantees**.

**Pattern References:** `pat-outbox-cdc`

**Model Schema:** Defined as `ingestion.cdc_config: {mode: outbox, outbox_table, key_column}`.

---

## P

### Partitioning

**Definition:** Organizing datasets into subdirectories or physical segments (e.g., by date, region, product category) to enable partition pruning, faster queries, and efficient maintenance operations.

**Examples:**
- Hive-style partitioning: `s3://bucket/table/year=2025/month=10/day=08/`
- Delta table partitioned by `date` and `region` for fast time-range and region-specific queries
- Hidden partitioning in Iceberg: Partition on `date(event_timestamp)` without exposing partition columns to queries

**Context:** Critical for **query performance**, **cost optimization**, **data lifecycle** management. Related to **compaction**, **Z-order**.

**Pattern References:** `pat-partitioning-strategies`

**Model Schema:** Defined in `dataset.partition_spec: {columns: [date, region], strategy: hive|hidden}`.

---

### Pipeline

**Definition:** A series of stages (ingestion, transformation, validation, serving) that processes data from sources to sinks, uniquely identified (e.g., `pip-ingest-orders`) and orchestrated as a unit.

**Examples:**
- `pip-ingest-orders`: Extract orders from MySQL via CDC → land in bronze → deduplicate → write to silver
- `pip-daily-sales-rollup`: Read silver sales → aggregate by region/date → write to gold
- `pip-ml-features-backfill`: Replay historical data → compute features → populate feature store

**Context:** Core entity in **logical model**. Contains multiple **stages**, operates on **datasets**, enforced by **checks**.

**Pattern References:** All patterns apply to pipeline stages

**Model Schema:** Defined in `pipelines[]` with `uid`, `name`, `mode`, `stages[]`, `orchestration`, `checks[]`.

---

### Poison Pill

**Definition:** A malformed, corrupted, or problematic record that causes repeated processing failures, blocking pipeline progress. Requires isolation (via DLQ) or special handling to prevent cascading failures.

**Examples:**
- JSON message with invalid UTF-8 encoding causing parser crash on every retry
- Record with NULL business key violating constraint, failing deduplication logic
- Extremely large record (100MB) exceeding memory limits and causing OOM errors

**Context:** Common failure mode in **streaming** and **batch** ingestion. Mitigated via **DLQ**, **schema validation**, **error handling**.

**Pattern References:** Addressed in `pat-dlq-pattern`, reliability patterns

**Model Schema:** Handled via `stage.dlq_config` with `max_retries` and `on_failure: dlq`.

---

### Processing Time

**Definition:** The timestamp when the system processes a record (e.g., when Kafka broker receives it, when Spark executor reads it). Contrasts with **event time** (when event occurred in real world).

**Examples:**
- Event occurred at 10:00 (`event_time`), arrived in Kafka at 10:02 (`processing_time`)
- Delayed mobile app upload: Event at 08:00, processed at 14:00 (6-hour processing delay)
- Processing time used for system metrics (throughput, latency), event time for business logic

**Context:** Related to **event time**, **watermarking**, **late arrival**. Processing time windows are simpler but less accurate for business semantics.

**Pattern References:** `pat-watermarking`, `pat-late-arrival-handling`

**Model Schema:** Automatically captured in pipeline metadata; `event_time_column` specifies which to use for windowing.

---

### Purpose-Based Access Control

**Definition:** A governance pattern that grants data access based on declared business purpose (e.g., "marketing campaign", "fraud investigation"), enforcing minimal necessary access and audit trails.

**Examples:**
- Data analyst requests access to customer PII for "churn analysis" purpose; access auto-revoked after 30 days
- Compliance auditor given read-only access for "SOC2 audit" purpose, logged for compliance reporting
- GDPR "right to be forgotten" enforcement: Only "legal compliance" purpose can access deleted customer data

**Context:** Advanced **governance** pattern. Related to **PII**, **compliance**, **access control**, **audit logs**.

**Pattern References:** `pat-purpose-based-access-control` (planned, Phase 4)

**Model Schema:** Defined in `governance.access_control: {type: purpose-based, allowed_purposes[], retention_days}`.

---

## Q

### Quality Gate

**Definition:** A validation checkpoint that blocks pipeline progression or deployment if data quality, schema, or conformance checks fail. Implements "fail-fast" for data quality.

**Examples:**
- Staging-to-production promotion: Block if freshness SLA violated or schema validation fails
- Pre-commit hook: Reject model changes if validator detects anti-patterns
- CI pipeline: Fail build if any conformance rule with severity=error triggers

**Context:** Related to **checks**, **conformance**, **CI/CD**, **governance**. Enforces quality standards before propagation.

**Pattern References:** `pat-quality-checks-defaults`, conformance rules

**Model Schema:** Configured in `checks[].on_failure: block` and CI integration via validator exit codes.

---

## R

### Replay

**Definition:** Reprocessing a portion of historical data from a defined starting point (e.g., Kafka offset, S3 timestamp, table version) to recover from failures, apply new logic, or populate new datasets.

**Examples:**
- Replay last 7 days of Kafka messages after fixing deduplication bug
- Replay Delta table from version 42 to recompute aggregates with new formula
- Replay CDC events from outbox table to populate new downstream consumer

**Context:** Related to **backfill**, **idempotency**, **time-travel**, **fault tolerance**. Requires **idempotent** transforms to be safe.

**Pattern References:** `pat-replay-backfill`, `pat-idempotent`

**Model Schema:** Triggered via `orchestration.replay_config: {start_timestamp, end_timestamp, source}`.

---

### Retention Policy

**Definition:** A governance rule specifying how long data is kept before archival (move to cheaper storage) or deletion, driven by compliance (GDPR, CCPA), cost, or business requirements.

**Examples:**
- PII data: Delete after 90 days per GDPR "right to be forgotten"
- Audit logs: Retain 7 years per SOC2 compliance
- Raw bronze data: Archive to Glacier after 30 days, delete after 1 year

**Context:** Critical for **governance**, **compliance**, **cost optimization**. Enforced via **conformance rules** and automated lifecycle policies.

**Pattern References:** Governance patterns, `rul-retention-required` conformance rule

**Model Schema:** Defined in `dataset.governance.retention_policy: {retain_days, archive_after_days}`.

---

### Retryable

**Definition:** A property where a failed operation can be safely retried (often requires **idempotency** to avoid duplicates or side effects). Enables fault tolerance.

**Examples:**
- REST API call with GET (safe to retry) vs. POST without idempotency key (unsafe)
- Database transaction that rolls back on failure (safe to retry)
- S3 write with overwrite semantics (safe to retry if idempotent filename)

**Context:** Core **reliability** trait. Related to **idempotent**, **exactly-once**, **backoff**, **circuit breaker**.

**Pattern References:** `pat-retryable`

**Model Schema:** Specified as `stage.traits: [retryable]` with `retry_config: {max_attempts, backoff_strategy}`.

---

## S

### SCD (Slowly Changing Dimension)

**Definition:** A pattern for tracking dimension changes over time in data warehouses:
- **Type 1**: Overwrite old value (no history)
- **Type 2**: Insert new row with effective/expiry dates and version flags (full history)
- **Type 6**: Hybrid (Type 1 + Type 2 attributes in same row)

**Examples:**
- Customer address changes: SCD Type 2 creates new row with `effective_from`, `effective_to`, `is_current` flag
- Product price updates: SCD Type 1 overwrites previous price (no history needed)
- Employee role changes: SCD Type 2 for full audit trail

**Context:** Core **dimensional modeling** pattern. Related to **merge/upsert**, **time-travel**, **slowly changing**.

**Pattern References:** Implied in transformation patterns (no dedicated file yet)

**Model Schema:** Defined as transform with `type: scd2` and `params: {business_key, effective_date_column}`.

---

### Schema Evolution

**Definition:** The controlled process of changing a dataset's schema (adding/removing columns, changing types, renaming) while maintaining backward or forward compatibility with existing consumers.

**Examples:**
- Add optional column `customer_tier` (backward-compatible: old readers ignore new column)
- Change `order_total` from INT to DECIMAL (forward-compatible with safe widening)
- Remove deprecated column `legacy_id` after 90-day deprecation period (breaking change with migration)

**Context:** Critical for **governance**, **contracts**, **agility**. Related to **versioning**, **compatibility**, lakehouse formats support built-in evolution.

**Pattern References:** `pat-schema-evolution`, `pat-contract-evolution`

**Model Schema:** Tracked in `dataset.schema_evolution: {policy: strict|permissive, compatibility: backward|forward|full}`.

---

### Schema-on-Read

**Definition:** A strategy where schema interpretation and validation occur at query/read time rather than at ingestion/write time. Maximizes flexibility but risks downstream failures from bad data.

**Examples:**
- Storing raw JSON in bronze layer, parsing/validating during silver transformation
- Parquet files read by Spark with inferred schema
- Data lake CSV files with no enforced schema, relying on consumers to handle variations

**Context:** Common in **data lakes**, **bronze layer**. Contrasts with **schema-on-write** (validation at ingestion). Tradeoff: flexibility vs. quality.

**Pattern References:** Bronze layer in `pat-medallion-lakehouse`, `ant-schema-on-read-abuse` (anti-pattern if overused)

**Model Schema:** Implied by `dataset.schema_validation: relaxed` or `layer: bronze`.

---

### Schema-on-Write

**Definition:** A strategy where schema is enforced and validated at ingestion/write time, ensuring data quality but reducing flexibility for schema changes.

**Examples:**
- Delta table with enforced schema: Reject writes with missing required columns or type mismatches
- Kafka schema registry: Producers must register and validate against Avro schema before publishing
- SQL database with NOT NULL constraints and foreign keys

**Context:** Common in **data warehouses**, **silver/gold layers**, **lakehouse** tables. Contrasts with **schema-on-read**. Tradeoff: quality vs. agility.

**Pattern References:** `pat-schema-enforcement`, silver/gold in `pat-medallion-lakehouse`

**Model Schema:** Specified as `dataset.schema_validation: strict` with `schema_ref` pointing to JSON Schema or Avro definition.

---

### Silent Drift

**Definition:** An anti-pattern where data schema, quality, or semantics change over time without detection, notification, or version control, causing subtle downstream failures or incorrect analytics.

**Examples:**
- Upstream API adds nullable field without announcement; downstream assumes non-null, causing crashes
- Source system changes date format from `YYYY-MM-DD` to `MM/DD/YYYY` without warning
- Gradual data quality degradation (NULL rate increasing from 1% to 20%) without alerts

**Context:** **Anti-pattern** indicating poor **governance**, **observability**, **contracts**. Mitigated via **schema validation**, **drift detection**, **contracts**.

**Pattern References:** `ant-silent-drift` (planned, Phase 4)

**Model Schema:** Detected via `checks[]` with `type: drift` and `params: {baseline, threshold}`.

---

### Sink

**Definition:** The destination where processed data is written. Can be storage (S3, Delta table), database (Postgres, Snowflake), API, message queue (Kafka), or index (Elasticsearch).

**Examples:**
- Delta table: Final destination for silver/gold datasets
- Kafka topic: Sink for streaming CDC events
- Elasticsearch index: Sink for search-optimized product catalog
- REST API: Sink for pushing enriched events to third-party SaaS

**Context:** Final stage in **pipeline**. Related to **dataset**, **serving**, **integration**. Paired with **source** (beginning of pipeline).

**Pattern References:** All serving patterns

**Model Schema:** Defined in final `stage.sink_config: {type, location, format, write_mode}`.

---

### SLA (Service-Level Agreement)

**Definition:** A formal commitment between data producer and consumer specifying performance metrics such as latency, freshness, availability, and quality. Violations trigger escalations.

**Examples:**
- Producer commits: 99.9% availability, <15min freshness, <0.1% error rate
- Consumer SLA violation: Alert if data not updated within 20 minutes
- Financial data SLA: 99.99% accuracy, zero tolerance for dropped records

**Context:** Key component of **contracts**, **governance**. Related to **SLO** (internal target), **freshness**, **quality**.

**Pattern References:** `pat-contract-testing`, `pat-data-sla-slo` (planned)

**Model Schema:** Defined in `contracts[].sla: {freshness_minutes, availability_percent, error_rate}`.

---

### SLO (Service-Level Objective)

**Definition:** An internal target for reliability or performance metrics, typically more stringent than the external **SLA** to provide buffer and prevent SLA violations.

**Examples:**
- SLA: 99.9% availability (allows 43 minutes downtime/month)
- SLO: 99.95% availability (21 minutes downtime/month) — internal target with safety margin
- Freshness SLA: <15min; SLO: <10min to account for variance

**Context:** Internal **reliability** metric. Related to **SLA**, **observability**, **alerting**.

**Pattern References:** `pat-data-sla-slo` (planned, Phase 4)

**Model Schema:** Defined in `governance.slo: {target_freshness_minutes, target_availability}`.

---

### Snapshot

**Definition:** A point-in-time view of a dataset, often versioned and immutable. Used for time-travel queries, reproducibility, auditing, or exporting consistent views.

**Examples:**
- Delta table snapshot: Version 42 represents state after specific commit
- Iceberg snapshot: Immutable metadata pointer to data files at specific timestamp
- Daily partition snapshot: Hive table partition `date=2025-10-08` frozen after EOD processing

**Context:** Core feature of **lakehouse** formats. Related to **time-travel**, **versioning**, **reproducibility**.

**Pattern References:** `pat-snapshot-export` (planned, Phase 4), time-travel in Delta/Iceberg/Hudi patterns

**Model Schema:** Accessed via `dataset.snapshot_id` or `dataset.timestamp` for time-travel queries.

---

### Snapshot Export

**Definition:** A storage pattern that periodically exports consistent point-in-time snapshots of datasets to cheaper long-term storage (e.g., S3 Glacier) for archival, compliance, or disaster recovery.

**Examples:**
- Monthly snapshot of customer dimension exported to Glacier for 7-year retention
- Daily snapshot of critical financial tables for audit compliance
- Quarterly data lake snapshot for ML model training reproducibility

**Context:** Related to **retention**, **compliance**, **cost optimization**, **disaster recovery**.

**Pattern References:** `pat-snapshot-export` (planned, Phase 4)

**Model Schema:** Configured in `dataset.snapshot_config: {schedule, export_location, retention_snapshots}`.

---

### Source

**Definition:** The origin of data for a pipeline. Can be databases (MySQL, Postgres), APIs (REST, GraphQL), files (S3, FTP), message queues (Kafka, SQS), or SaaS tools (Salesforce, Stripe).

**Examples:**
- MySQL database: Source for CDC ingestion pipeline
- REST API: Source for batch pull of daily records
- S3 bucket: Source for file drop ingestion
- Kafka topic: Source for streaming ingestion

**Context:** First stage in **pipeline**. Related to **ingestion**, **connectors**. Paired with **sink** (end of pipeline).

**Pattern References:** All ingestion patterns

**Model Schema:** Defined in first `stage.source_config: {type, location, format, credentials_ref}`.

---

### Stage

**Definition:** A discrete step in a pipeline (e.g., `stg-ingest`, `stg-validate`, `stg-transform-dedupe`) with specific inputs, outputs, transformations, and configuration. Stages are chained to form pipelines.

**Examples:**
- Ingestion stage: Read from Kafka, write to bronze Delta table
- Transformation stage: Deduplicate, validate schema, write to silver
- Serving stage: Aggregate, apply business logic, write to gold dimensional mart

**Context:** Core building block of **pipeline**. Contains **transforms**, **checks**, configuration. Related to **orchestration**.

**Pattern References:** All patterns apply at stage level

**Model Schema:** Defined in `pipelines[].stages[]` with `uid`, `type`, `transforms[]`, `source_config`, `sink_config`.

---

### Streaming

**Definition:** A mode of data processing where unbounded data flows (e.g., Kafka, Kinesis) are continuously ingested and processed with low latency (milliseconds to seconds).

**Examples:**
- Kafka Streams application consuming click events, aggregating, publishing to output topic
- Flink job processing sensor data with windowed joins and pattern detection
- Spark Structured Streaming reading from Kinesis, writing to Delta with micro-batch triggers

**Context:** Contrasts with **batch** (bounded). Related to **micro-batch**, **event time**, **watermarking**, **exactly-once**.

**Pattern References:** `pat-streaming-ingest`, `pat-windowed-aggregation`, `pat-watermarking`

**Model Schema:** Specified as `pipeline.mode: streaming` with `watermark_config` and `checkpoint_config`.

---

## T

### Temporal Join

**Definition:** A transformation pattern that joins datasets based on overlapping time ranges or effective dates, often used for enriching events with slowly changing dimension attributes.

**Examples:**
- Join orders (event time) with customer dimension (effective dates) to get customer tier at time of order
- Join transactions with exchange rates valid at transaction timestamp
- Join sensor readings with device metadata valid during reading period

**Context:** Advanced **transformation** pattern. Related to **SCD Type 2**, **windowing**, **event time**.

**Pattern References:** `pat-temporal-joins` (planned, Phase 4)

**Model Schema:** Defined as transform with `type: temporal_join` and `params: {left_time_column, right_valid_from, right_valid_to}`.

---

### Time-Travel

**Definition:** Querying historical versions of a dataset by timestamp or version ID. Supported natively by lakehouse formats (Delta, Iceberg, Hudi) for reproducibility, debugging, and auditing.

**Examples:**
- `SELECT * FROM orders VERSION AS OF 42` (Delta version-based)
- `SELECT * FROM customers FOR SYSTEM_TIME AS OF '2025-09-01'` (Iceberg timestamp-based)
- Reproduce ML model training: Query feature tables as of training timestamp

**Context:** Enabled by **snapshot** management in **lakehouse** formats. Related to **versioning**, **reproducibility**, **audit**.

**Pattern References:** Lakehouse format patterns (Delta/Iceberg/Hudi)

**Model Schema:** Accessed via query syntax; snapshots tracked in `dataset.snapshots[]` metadata.

---

### Trait

**Definition:** A reusable property or capability (e.g., `idempotent`, `retryable`, `lineage-tracked`, `pii-containing`) that can be composed onto patterns, stages, or datasets to express cross-cutting concerns.

**Examples:**
- Stage traits: `[idempotent, retryable]` indicates safe to retry without side effects
- Dataset traits: `[pii-containing, append-only]` triggers retention and access control rules
- Pipeline traits: `[lineage-tracked, sla-critical]` enables enhanced observability

**Context:** Enables **composability**, **conformance checking**, **governance**. Related to **patterns**, **checks**.

**Pattern References:** `pat-idempotent`, `pat-retryable` are trait patterns

**Model Schema:** Defined as `traits: [trait1, trait2]` on stages, datasets, pipelines. Validates against allowed trait enum.

---

### Transform

**Definition:** A logical operation applied to datasets (e.g., filter, join, aggregate, upsert, deduplicate) within a pipeline stage, uniquely identified (e.g., `trf-dedupe-orders`).

**Examples:**
- Filter transform: Remove test user records
- Join transform: Enrich orders with customer dimension
- Aggregate transform: Compute daily sales by region
- Upsert transform: Merge CDC changes into target table

**Context:** Core building block of **pipeline stages**. Related to **patterns**, **datasets**, **lineage**.

**Pattern References:** All transformation patterns

**Model Schema:** Defined in `stage.transforms[]` with `uid`, `type`, `params`, `input_datasets`, `output_dataset`.

---

### Transactional Sink

**Definition:** A sink that supports atomic commits (all-or-nothing writes), enabling exactly-once guarantees in streaming pipelines via two-phase commit or idempotent writes.

**Examples:**
- Delta table sink with transactional commit protocol
- Postgres sink with 2-phase commit in Flink for exactly-once
- Iceberg sink with snapshot isolation for atomic writes

**Context:** Enables **exactly-once** semantics in **streaming**. Related to **checkpoint**, **idempotent**, **ACID**.

**Pattern References:** `pat-exactly-once-transactional-sinks` (planned, Phase 4)

**Model Schema:** Specified as `sink_config.transactional: true` with checkpoint integration.

---

## U

### UID (Unique Identifier)

**Definition:** A globally unique string identifying entities (systems, pipelines, patterns, datasets, etc.) in format `{type_code}-{kebab-name}`. Examples: `sys-order-processing`, `pat-cdc-outbox`, `ds-customers-silver`.

**Type Codes:**
- `sys-`: System
- `dom-`: Domain
- `pip-`: Pipeline
- `stg-`: Stage
- `trf-`: Transform
- `ds-`: Dataset
- `chk-`: Check
- `pat-`: Pattern
- `ctr-`: Contract
- `lin-`: Lineage
- `sch-`: Schedule

**Examples:**
- `pat-medallion-lakehouse`: Pattern UID
- `pip-ingest-orders`: Pipeline UID
- `ds-orders-bronze`: Dataset UID

**Context:** Fundamental to **governance**, **lineage**, **cross-referencing**. Enforced via conformance rules and validators.

**Pattern References:** All patterns and model entities use UIDs

**Model Schema:** Required field `uid` on all major entities, validated against UID format regex.

---

### Upsert

**Definition:** See **Merge / Upsert**.

---

## V

### Vacuum

**Definition:** A cleanup operation that removes old file versions, deleted records, or tombstones in lakehouse formats to reclaim storage and reduce metadata overhead.

**Examples:**
- Delta `VACUUM orders RETAIN 168 HOURS` (delete files older than 7 days not referenced by active snapshots)
- Iceberg expire snapshots older than 30 days
- Hudi clean: Remove old file slices after compaction

**Context:** Essential maintenance for **lakehouse** formats. Related to **compaction**, **retention**, **cost optimization**.

**Pattern References:** `pat-compaction`, `pat-vacuum-optimize-policies` (planned)

**Model Schema:** Configured in `dataset.maintenance: {vacuum_retention_hours, vacuum_schedule}`.

---

## W

### Watermark

**Definition:** A timestamp threshold in streaming systems below which all events are assumed to have arrived, enabling window closure, result emission, and state cleanup.

**Examples:**
- Watermark at `10:55` for 1-hour tumbling windows: All events before `09:00` have arrived, safe to emit `08:00-09:00` window result
- Allowed lateness: 5 minutes → watermark trails max event time by 5 minutes
- Late data: Event with timestamp before watermark → routed to late data table or dropped

**Context:** Core **streaming** concept. Related to **event time**, **windowing**, **late arrival**, **completeness**.

**Pattern References:** `pat-watermarking`, `pat-late-arrival-handling`

**Model Schema:** Configured in `stage.watermark_config: {column, delay_minutes, allowed_lateness_minutes}`.

---

### Window

**Definition:** A time-bounded grouping of events in streaming or batch processing for aggregation or analysis. Common types: tumbling (fixed, non-overlapping), sliding (overlapping), session (dynamic by inactivity gap).

**Examples:**
- Tumbling: 1-hour non-overlapping windows for hourly aggregates
- Sliding: 5-minute windows, sliding every 1 minute for real-time dashboards
- Session: Group user clicks into sessions with 30-minute inactivity gap

**Context:** Core **streaming** and **aggregation** concept. Related to **watermarking**, **event time**, **late arrival**.

**Pattern References:** `pat-windowed-aggregation`, `pat-watermarking`

**Model Schema:** Defined in `transform.window_config: {type: tumbling|sliding|session, size_minutes, slide_minutes}`.

---

### Workload Rightsizing

**Definition:** A cost optimization pattern that adjusts compute resources (cluster size, instance types, concurrency) to match actual workload requirements, avoiding over-provisioning.

**Examples:**
- Databricks cluster autoscaling from 2 to 10 workers based on queue depth
- Snowflake warehouse downsizing from XL to L after analyzing query patterns
- Spot instance fleets for batch jobs with flexible completion time

**Context:** Related to **cost optimization**, **auto-stop/resume**, **observability**. Requires usage monitoring.

**Pattern References:** `pat-workload-rightsizing` (planned, Phase 4)

**Model Schema:** Configured in `orchestration.runtime.autoscaling: {min_workers, max_workers, scaling_metric}`.

---

## Z

### Z-Order / Clustering

**Definition:** A data layout optimization that colocalizes related rows (by common filter columns) to improve query performance by minimizing data scanned. Used in Delta Lake, Databricks, Snowflake.

**Examples:**
- Delta `OPTIMIZE table ZORDER BY (customer_id, region)` for queries filtering on these columns
- Snowflake automatic clustering on `(order_date, customer_id)`
- Databricks liquid clustering for adaptive reordering as query patterns evolve

**Context:** Related to **partitioning**, **compaction**, **query optimization**. Tradeoff: write overhead vs. read performance.

**Pattern References:** `pat-partitioning-strategies`, `pat-compaction`

**Model Schema:** Configured in `dataset.clustering: {columns: [col1, col2], strategy: zorder|liquid}`.

---

## Summary

**Total Terms:** 76

**Coverage by Category:**
- **Architecture & Patterns:** 9 terms (Lakehouse, Medallion, CQRS, Anti-Pattern, Pattern, Domain, Trait, UID, Pipeline)
- **Ingestion:** 7 terms (CDC, Ingestion, Source, Outbox, Multi-Region Ingest, Edge Batching, Backpressure)
- **Transformation:** 8 terms (Transform, Merge/Upsert, Deduplication, SCD, Window, Temporal Join, Debug Sampling, Aggregation)
- **Storage & Formats:** 10 terms (Delta, Iceberg, Hudi, Compaction, Vacuum, Optimize, Partitioning, Z-Order, Snapshot, Snapshot Export)
- **Streaming & Time:** 8 terms (Streaming, Batch, Micro-Batch, Event Time, Processing Time, Watermark, Late Arrival, Time-Travel)
- **Reliability:** 9 terms (Idempotent, Retryable, Exactly-Once, DLQ, Poison Pill, Checkpoint, Circuit Breaker, Replay, Backfill)
- **Quality & Checks:** 5 terms (Check, Freshness, Quality Gate, Silent Drift, Schema Evolution)
- **Governance:** 9 terms (Governance, Contract, SLA, SLO, Retention Policy, Purpose-Based Access, Differential Privacy, Lineage, Lineage Completeness)
- **Serving:** 4 terms (Sink, API Façade, Near-Real-Time, Dimensional Mart)
- **Infrastructure:** 5 terms (Orchestration, Stage, Dataset, Transactional Sink, Workload Rightsizing, Auto-Stop/Resume)
- **Misc:** 2 terms (Append-Only, Schema-on-Read/Write)

---

## Cross-Reference Index

**By Pattern UID:**
- Ingestion: `pat-file-drop-microbatch`, `pat-streaming-ingest`, `pat-api-pull`, `pat-cdc-log-based`, `pat-outbox-cdc`, `pat-multi-region-ingest`, `pat-edge-batching`, `pat-backpressure-strategies`
- Transformation: `pat-deduplication`, `pat-merge-upsert`, `pat-windowed-aggregation`, `pat-temporal-joins`, `pat-debug-sampling`
- Storage: `pat-compaction`, `pat-partitioning-strategies`, `pat-medallion-lakehouse`, `pat-snapshot-export`, `pat-vacuum-optimize-policies`
- Serving: `pat-cqrs-read-model`, `pat-dimensional-mart`, `pat-api-facade-lakehouse`, `pat-near-realtime-bi-aggregates`
- Governance: `pat-contract-testing`, `pat-contract-evolution`, `pat-schema-enforcement`, `pat-purpose-based-access-control`, `pat-differential-privacy-sketch`
- Observability: `pat-quality-checks-defaults`, `pat-lineage-capture`, `pat-data-sla-slo`, `pat-lineage-completeness-metric`
- Reliability: `pat-idempotent`, `pat-retryable`, `pat-replay-backfill`, `pat-watermarking`, `pat-late-arrival-handling`, `pat-exactly-once-transactional-sinks`, `pat-circuit-breaker-data-pipelines`
- Cost: `pat-workload-rightsizing`, `pat-auto-stop-resume`
- Anti-Patterns: `ant-dual-write`, `ant-schema-on-read-abuse`, `ant-single-giant-silver-table`, `ant-no-dlq`, `ant-silent-drift`

**By Model Schema Section:**
- `datasets[]`: Dataset, Format (Delta/Iceberg/Hudi), Partitioning, Clustering, Traits, Checks
- `pipelines[]`: Pipeline, Mode (Batch/Streaming/Micro-Batch), Stages, Orchestration
- `stages[]`: Stage, Transforms, Source/Sink Config, Checkpoint, Watermark, DLQ
- `contracts[]`: Contract, SLA, Schema Ref, Evolution Policy
- `governance`: Retention, Classification, Access Control, Lineage
- `checks[]`: Check, Freshness, Volume, Schema, Drift

---

**Next Steps:**
- See `/taxonomy/02-taxonomy-index.yaml` for complete pattern catalog
- See `/model/model.schema.yaml` for logical model schema definitions
- See `/docs/70-how-to-model-systems.md` for modeling walkthrough using these terms

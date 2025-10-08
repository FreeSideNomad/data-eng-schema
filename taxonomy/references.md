---
version: 0.1.0
status: draft
owners: [data-platform-team]
last_updated: 2025-10-08
source_of_truth: /taxonomy/references.md
---

# References & Citations

This document catalogs external sources, papers, books, and articles that inform the patterns and anti-patterns in the taxonomy.

## Link Policy

1. **Stable Links**: Prefer DOIs, permalinks, or archived URLs (e.g., archive.org) over direct blog links.
2. **Attribution**: Always credit original authors and publication venues.
3. **Version Control**: If a reference is updated, note the version/date accessed.
4. **Non-Commercial**: Prefer open-access sources; link to paywalled content only when no alternative exists.

---

## Books

### Data Engineering & Architecture

- **Kleppmann, Martin.** *Designing Data-Intensive Applications: The Big Ideas Behind Reliable, Scalable, and Maintainable Systems.* O'Reilly Media, 2017.
  - Topics: Replication, partitioning, transactions, consistency, data models, batch/stream processing.
  - Relevance: Foundational concepts for reliability, exactly-once, idempotency, CDC.

- **Reis, Joe & Housley, Matt.** *Fundamentals of Data Engineering: Plan and Build Robust Data Systems.* O'Reilly Media, 2022.
  - Topics: Data lifecycle, architecture patterns, orchestration, governance.
  - Relevance: Taxonomy structure, medallion architecture, governance patterns.

- **Narkhede, Neha, Shapira, Gwen, & Palino, Todd.** *Kafka: The Definitive Guide.* O'Reilly Media, 2017.
  - Topics: Streaming ingestion, exactly-once semantics, partitioning, consumer offsets.
  - Relevance: Streaming patterns, watermarking, backpressure.

- **Kimball, Ralph & Ross, Margy.** *The Data Warehouse Toolkit: The Definitive Guide to Dimensional Modeling.* 3rd Edition, Wiley, 2013.
  - Topics: Star schema, slowly changing dimensions, conformed dimensions.
  - Relevance: Dimensional modeling, SCD patterns, serving layer.

### Software Design Patterns

- **Gamma, Erich, et al.** *Design Patterns: Elements of Reusable Object-Oriented Software.* Addison-Wesley, 1994.
  - Topics: Classic GoF patterns (Factory, Observer, Strategy, etc.).
  - Relevance: Inspiration for pattern documentation structure and terminology.

- **Hohpe, Gregor & Woolf, Bobby.** *Enterprise Integration Patterns: Designing, Building, and Deploying Messaging Solutions.* Addison-Wesley, 2003.
  - Topics: Message routing, transformation, dead-letter channels, idempotent receiver.
  - Relevance: Ingestion patterns, DLQ, idempotency, CDC.

---

## Papers & Articles

### Change Data Capture

- **Debezium Documentation.** *CDC Patterns: Outbox, Log-Based Replication.*
  - URL: https://debezium.io/documentation/
  - Relevance: Outbox pattern, log-based CDC, Kafka Connect.

- **Microsoft SQL Server.** *Change Tracking vs. Change Data Capture.*
  - URL: https://learn.microsoft.com/en-us/sql/relational-databases/track-changes/
  - Relevance: Change tables CDC pattern.

### Streaming & Windowing

- **Akidau, Tyler, et al.** *The Dataflow Model: A Practical Approach to Balancing Correctness, Latency, and Cost in Massive-Scale, Unbounded, Out-of-Order Data Processing.* VLDB 2015.
  - URL: https://research.google/pubs/pub43864/
  - Relevance: Watermarking, windowing, event-time vs. processing-time.

- **Apache Flink Documentation.** *Event Time and Watermarks.*
  - URL: https://nightlies.apache.org/flink/flink-docs-stable/docs/concepts/time/
  - Relevance: Late-arrival handling, windowed aggregation.

### Lakehouse & Table Formats

- **Armbrust, Michael, et al.** *Delta Lake: High-Performance ACID Table Storage over Cloud Object Stores.* VLDB 2020.
  - URL: https://databricks.com/research/delta-lake-paper
  - Relevance: Delta Lake maintenance, ACID, time-travel, Z-order.

- **Apache Iceberg Documentation.** *Iceberg Table Spec.*
  - URL: https://iceberg.apache.org/spec/
  - Relevance: Iceberg maintenance, snapshot management, schema evolution.

- **Apache Hudi Documentation.** *Hudi Overview.*
  - URL: https://hudi.apache.org/docs/overview
  - Relevance: Hudi maintenance, upserts, clustering.

### Data Contracts & Governance

- **Atlan Blog.** *What Are Data Contracts? A Comprehensive Guide.*
  - URL: https://atlan.com/data-contracts/
  - Relevance: Data contract pattern, SLA, schema evolution.

- **Confluent.** *Schema Registry and Compatibility Types.*
  - URL: https://docs.confluent.io/platform/current/schema-registry/
  - Relevance: Schema evolution policy, backward/forward compatibility.

### Observability & Data Quality

- **Monte Carlo Data.** *Data Observability: The Five Pillars.*
  - URL: https://www.montecarlodata.com/blog-what-is-data-observability/
  - Relevance: Freshness, completeness, drift detection, anomaly detection.

- **Great Expectations Documentation.** *Data Quality Checks.*
  - URL: https://docs.greatexpectations.io/
  - Relevance: Quality checks defaults, conformance rules.

### Reliability & Fault Tolerance

- **Nygard, Michael.** *Release It! Design and Deploy Production-Ready Software.* 2nd Edition, Pragmatic Bookshelf, 2018.
  - Topics: Circuit breaker, bulkhead, timeout, graceful degradation.
  - Relevance: Circuit breaker, poison-pill handling, reliability patterns.

- **AWS.** *Implementing the Retry Pattern.*
  - URL: https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/
  - Relevance: Retryable operations, backoff strategies.

---

## Industry Blogs & Resources

- **Databricks Engineering Blog**
  - URL: https://databricks.com/blog/category/engineering
  - Topics: Medallion architecture, Delta Lake, optimizations.

- **Netflix Tech Blog**
  - URL: https://netflixtechblog.com/
  - Topics: Streaming, data quality, feature stores.

- **Uber Engineering Blog**
  - URL: https://eng.uber.com/
  - Topics: Real-time data platforms, lineage, governance.

- **Airbnb Engineering Blog**
  - URL: https://medium.com/airbnb-engineering
  - Topics: Data quality, lineage, orchestration.

- **dbt Labs Resources**
  - URL: https://docs.getdbt.com/
  - Topics: Transformation patterns, tests, documentation.

---

## Open-Source Projects

- **Apache Spark**
  - URL: https://spark.apache.org/
  - Relevance: Batch/streaming transformation, partitioning, joins.

- **Apache Flink**
  - URL: https://flink.apache.org/
  - Relevance: Streaming, windowing, exactly-once.

- **Debezium**
  - URL: https://debezium.io/
  - Relevance: CDC patterns, Kafka Connect.

- **dbt (data build tool)**
  - URL: https://www.getdbt.com/
  - Relevance: Transformation patterns, incremental models, tests.

- **Great Expectations**
  - URL: https://greatexpectations.io/
  - Relevance: Data quality checks, validation.

- **Apache Airflow**
  - URL: https://airflow.apache.org/
  - Relevance: Orchestration, backfill, replay.

---

## Standards & Specifications

- **JSON Schema (2020-12)**
  - URL: https://json-schema.org/draft/2020-12/json-schema-core.html
  - Relevance: Logical model schema definition.

- **OpenLineage**
  - URL: https://openlineage.io/
  - Relevance: Lineage capture, metadata standards.

- **GDPR (General Data Protection Regulation)**
  - URL: https://gdpr-info.eu/
  - Relevance: Erasure pattern, retention policies, PII classification.

---

## Citation Examples in Pattern Files

When referencing sources in pattern YAML files, use this format:

```yaml
references:
  - title: "Designing Data-Intensive Applications"
    author: "Martin Kleppmann"
    year: 2017
    url: "https://dataintensive.net/"
    relevance: "Discusses idempotency and exactly-once semantics in distributed systems."

  - title: "The Dataflow Model (VLDB 2015)"
    author: "Tyler Akidau et al."
    url: "https://research.google/pubs/pub43864/"
    relevance: "Foundational paper on watermarking and windowing in streaming systems."
```

---

**Contribution Guidelines**:
- Add new references via PR to this file.
- Ensure all links are accessible and stable.
- Provide context on why the reference is relevant to the taxonomy.

---

**Next**: See `/docs/40-governance-and-rfc.md` for UID scheme and contribution workflow.

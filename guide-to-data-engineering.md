---
version: 0.2.0
status: draft
last_updated: 2025-10-09
source: Based on Data Engineering Taxonomy v0.2.0
audience: [intermediate-engineers, senior-engineers, architects]
estimated_reading_time: 4-6 hours
---

# The Comprehensive Guide to Modern Data Engineering

**Part 1: Foundations (Chapters 1-3)**

---

## Chapter 1: Introduction to Modern Data Engineering

### 1.1 The Evolution of Data Engineering

The field of data engineering has undergone a remarkable transformation over the past two decades. What began as batch-oriented extract-transform-load (ETL) processes running nightly has evolved into sophisticated, real-time data platforms capable of handling petabytes of information with sub-second latency.

**From Batch to Real-Time**: Traditional data warehouses operated on a daily cycle. Organizations would run overnight batch jobs to extract data from operational systems, transform it, and load it into analytical databases. Business decisions were made on yesterday's data. Today's data platforms operate on a continuum from per-event streaming (milliseconds) to micro-batch processing (seconds to minutes) to traditional batch (hours to days). This shift wasn't driven by technology alone—it emerged from business needs for faster decision-making, real-time personalization, and immediate detection of fraud or anomalies.

**The Lakehouse Revolution**: The dichotomy between data lakes (cheap storage, poor performance) and data warehouses (fast queries, expensive storage) has collapsed. Modern lakehouse architectures combine the best of both worlds: scalable object storage (S3, GCS, Azure Blob) with ACID transactions, schema enforcement, and optimized query performance. Technologies like Delta Lake, Apache Iceberg, and Apache Hudi enable data engineers to build unified platforms that serve both exploratory data science and production analytics.

**The Rise of Event-Driven Architecture**: Modern data systems increasingly embrace event-driven patterns. Rather than periodically polling databases for changes, systems publish events as they occur. Change Data Capture (CDC) streams database modifications in real-time. Microservices communicate through event buses. This architectural shift enables lower latency, better decoupling, and more scalable systems—but also introduces challenges around ordering, exactly-once semantics, and eventual consistency.

### 1.2 Core Principles of Modern Data Engineering

Six fundamental principles underpin effective data engineering:

**1. Idempotency and Retryability**

In distributed systems, failures are inevitable. Networks partition, processes crash, and operations timeout. The cornerstone of reliable data systems is designing operations that can be safely retried without unintended side effects.

*Idempotency* means applying an operation multiple times produces the same result as applying it once. Rather than appending records that might create duplicates, use merge/upsert operations based on business keys. Rather than incrementing counters, write absolute values. Rather than "ADD 1 to inventory," write "inventory = 42."

*Retryability* ensures operations can be safely retried when they fail. This requires distinguishing transient failures (network timeout, temporary service unavailability) from permanent failures (authentication error, schema violation). Implement exponential backoff with jitter to prevent retry storms, and use circuit breakers to prevent cascading failures across systems.

**2. Schema Evolution and Data Contracts**

Data schemas change as businesses evolve. Products add new features. Regulations require new fields. Analytics teams need additional dimensions. The challenge is evolving schemas without breaking existing consumers or forcing synchronized deployments across distributed teams.

*Data contracts* formalize agreements between producers and consumers: schema definitions, quality guarantees, service-level agreements (SLAs), and evolution policies. Contracts specify compatibility modes—backward (new schema can read old data), forward (old schema can read new data), or full (both directions).

*Schema evolution* must be governed. Adding optional fields with defaults maintains backward compatibility. Widening types (int to long) is safe. Removing fields, narrowing types, or changing field names are breaking changes requiring migration periods and consumer coordination.

**3. Exactly-Once Semantics**

Many data engineering use cases—financial transactions, billing, inventory management—cannot tolerate duplicates or data loss. Achieving exactly-once processing requires combining multiple techniques:

- *Idempotent writes*: Operations that safely deduplicate at the sink
- *Transactional commits*: Atomically commit both processing state and output
- *Unique record IDs*: Track processed records to detect duplicates
- *Checkpointing*: Maintain durable state of what has been processed

While exactly-once is the strongest guarantee, it comes with performance overhead. Many systems operate effectively with at-least-once delivery combined with idempotent processing—a pragmatic middle ground.

**4. Separation of Concerns Through Layering**

Not all data serves the same purpose. Raw data needs preservation for auditing and debugging. Analysts need clean, validated data. Business users need optimized aggregates. A single layer cannot efficiently serve all these needs.

The *medallion architecture* organizes data into three progressive layers:
- **Bronze (Raw)**: Untransformed data in original format, providing an audit trail
- **Silver (Cleaned)**: Deduplicated, validated, schema-enforced data ready for analytics
- **Gold (Curated)**: Business-ready aggregates, dimensional models, optimized for consumption

This separation enables different optimization strategies per layer while maintaining clear lineage from raw to refined.

**5. Partitioning and Optimization**

Query performance at scale requires minimizing data scanned. *Partitioning* organizes data into physical segments that enable partition pruning—skipping irrelevant data based on filter predicates.

Time-based partitioning (by date or hour) suits event logs and time-series data. Hash partitioning distributes data evenly across buckets for high-cardinality keys. Range partitioning groups related values (geographic regions, product categories). Hybrid strategies combine multiple levels.

Beyond partitioning, *compaction* addresses the small files problem. Streaming ingestion creates thousands of tiny files, degrading query performance. Periodic compaction merges small files into optimally-sized chunks (128MB-1GB), reducing metadata overhead and improving throughput.

**6. Observability and Data Quality**

You cannot improve what you cannot measure. Modern data platforms instrument pipelines with comprehensive metrics:

- *Freshness*: How long from event occurrence to query availability?
- *Completeness*: Are we missing records? What's the null rate?
- *Validity*: Do values conform to expected formats and constraints?
- *Consistency*: Do related datasets align? Are there referential integrity violations?

Quality checks should fail fast—rejecting bad data at ingestion rather than discovering issues downstream. Data contracts specify quality SLAs. Lineage tracking enables root cause analysis when issues occur.

### 1.3 The Data Engineering Lifecycle

Modern data platforms implement a consistent lifecycle pattern, regardless of specific technologies:

**Stage 1: Ingestion**

Data enters the platform from diverse sources: transactional databases via CDC, APIs via scheduled pulls, streaming events from Kafka, files dropped to object storage. The ingestion layer handles:

- *Protocol translation*: REST to Parquet, database rows to Avro, JSON to Delta
- *Initial validation*: Schema conformance, required field presence
- *Metadata enrichment*: Ingestion timestamps, source system identifiers
- *Landing in bronze*: Preserving raw data for audit and replay

Ingestion patterns vary by source characteristics. Streaming ingest (Kafka, Kinesis) provides low latency but requires careful watermarking and late-arrival handling. Batch file ingestion is simple but introduces latency. CDC captures database changes with minimal source impact but requires coordinating snapshot and incremental loads.

**Stage 2: Transformation**

The transformation layer refines raw data into reliable analytical datasets:

- *Deduplication*: Removing duplicates based on business keys and time windows
- *Validation*: Enforcing schemas, data types, and business rules
- *Enrichment*: Joining with reference data, calculating derived fields
- *Standardization*: Consistent naming, unified time zones, normalized values
- *Privacy handling*: PII classification, masking, anonymization

Transformations bridge bronze to silver, converting messy reality into clean, trusted data. This layer implements business logic: slowly changing dimensions, surrogate key generation, and historical tracking.

**Stage 3: Aggregation and Modeling**

The gold layer prepares data for specific consumption patterns:

- *Dimensional modeling*: Star schemas with fact tables (measurements) and dimension tables (context)
- *Pre-aggregation*: Hourly, daily, or monthly rollups that accelerate queries
- *Denormalization*: Joining related entities to eliminate query-time joins
- *Optimization*: Partitioning, clustering, and indexing for access patterns

Gold layer datasets trade storage for query performance. A customer fact table might store 100TB but enable millisecond dashboard queries by pre-joining orders, products, and demographics.

**Stage 4: Serving**

Different consumers require different interfaces:

- *BI tools* query dimensional models via SQL
- *ML systems* read feature tables from feature stores
- *Operational systems* consume events or query APIs
- *Real-time dashboards* poll micro-batch aggregates

The serving layer implements CQRS (Command Query Responsibility Segregation) patterns—separating write-optimized from read-optimized models. Event-driven projections asynchronously materialize denormalized read models, enabling high-performance queries without impacting transaction processing.

**Stage 5: Governance and Observability**

Cross-cutting concerns span all stages:

- *Lineage tracking*: What upstream data feeds this dashboard? What breaks if we change this schema?
- *Data quality monitoring*: Freshness alerts, completeness checks, drift detection
- *Access control*: Row-level security, column masking, purpose-based access
- *Retention management*: Time-to-live policies, archival, GDPR erasure
- *Cost optimization*: Storage tiering, auto-stop clusters, partition expiration

### 1.4 Key Terminology

Understanding modern data engineering requires fluency with its vocabulary:

**Append-Only**: A storage pattern where records are only inserted, never updated in place. All changes represented as new inserts, preserving complete history. Essential for audit trails and event sourcing.

**Checkpoint**: A recoverable state snapshot enabling exactly-once semantics and fault recovery. Streaming systems checkpoint consumer offsets and watermarks to resume processing after failures.

**Event Time vs. Processing Time**: *Event time* is when something happened in the real world. *Processing time* is when the system processes it. Late-arriving events (event time hours ago, processing time now) require special handling via watermarks and allowed lateness.

**Lakehouse**: Architecture combining data lake scalability with data warehouse reliability through table formats (Delta, Iceberg, Hudi) that provide ACID transactions over object storage.

**Micro-Batch**: Processing mode where small batches are processed frequently (seconds to minutes), blending batch simplicity with near-real-time latency. The middle ground between per-event streaming and daily batch.

**SCD (Slowly Changing Dimension)**: Patterns for tracking dimensional changes:
- *Type 1*: Overwrite (no history)
- *Type 2*: Insert new row with effective dates (full history)
- *Type 6*: Hybrid approach combining current and previous values

**Surrogate Key**: Synthetic identifier (often auto-increment integer) used as dimension table primary key instead of natural business keys. Enables handling multiple versions (SCD Type 2) and improves join performance.

**Watermark**: Timestamp threshold in streaming systems below which all events are assumed to have arrived. Enables window closure and result emission while handling out-of-order delivery.

---

## Chapter 2: Core Concepts and Foundational Patterns

### 2.1 Idempotency: The Foundation of Reliability

#### Understanding Idempotency

Idempotency is the single most important property for building reliable distributed data systems. An operation is idempotent if applying it multiple times produces the same result as applying it once. In formal terms: `f(f(x)) = f(x)`.

Consider a non-idempotent operation: appending a record to a table. If the operation succeeds but the acknowledgment is lost due to a network partition, the client cannot distinguish between failure and success. Retrying the operation creates a duplicate. Scale this across millions of operations daily, and data quality degrades rapidly.

#### Natural Idempotency Patterns

The most elegant solutions achieve idempotency naturally through operation design:

**Upsert/Merge Operations**: Rather than inserting records, use merge operations with business keys:

```sql
MERGE INTO orders_silver USING orders_bronze
ON orders_silver.order_id = orders_bronze.order_id
WHEN MATCHED THEN UPDATE SET
    status = orders_bronze.status,
    updated_at = orders_bronze.updated_at
WHEN NOT MATCHED THEN INSERT *;
```

This operation is naturally idempotent—running it twice produces the same result as running it once. The business key (`order_id`) ensures each order appears exactly once.

**Set Operations**: Rather than incrementing counters (`counter = counter + 1`), write absolute values (`counter = 42`). This eliminates the state dependency that makes increments non-idempotent.

**Deterministic Transformations**: Stateless functions that produce identical outputs for identical inputs are inherently idempotent. Filtering, projection, and stateless enrichment fall into this category.

#### Explicit Deduplication Mechanisms

When natural idempotency isn't achievable, implement explicit deduplication:

**Unique ID Tracking**: Attach unique identifiers to each record (UUID, event_id, sequence number). Before processing, check if the ID has been seen:

```python
def process_message_idempotent(message_id, message_data, processed_ids_cache):
    if message_id in processed_ids_cache:
        return  # Already processed, skip

    # Process message
    result = process(message_data)

    # Mark as processed
    processed_ids_cache.add(message_id)
    return result
```

The deduplication state must be durable and highly available. Redis, DynamoDB, or database tables can serve this role. Set appropriate TTLs to bound state growth.

**Content-Based Deduplication**: Hash the entire record and check if the hash exists. This catches duplicates even when explicit IDs aren't available:

```python
import hashlib
import json

def record_hash(record):
    canonical = json.dumps(record, sort_keys=True)
    return hashlib.sha256(canonical.encode()).hexdigest()
```

**Transactional Deduplication**: Combine idempotency checks with data writes in a single transaction:

```sql
BEGIN TRANSACTION;

-- Try to insert deduplication record
INSERT INTO processed_messages (message_id, processed_at)
VALUES ('msg-12345', NOW());
-- If this fails due to UNIQUE constraint, the entire transaction rolls back

-- Write actual data
INSERT INTO orders (order_id, customer_id, amount)
VALUES ('ORD-789', 'CUST-123', 99.99);

COMMIT;
```

#### Trade-offs and Considerations

**Latency Impact**: Deduplication adds milliseconds of latency per record for state lookups. At scale, optimize with:
- In-memory caches (Redis) for hot IDs
- Batch lookups rather than individual queries
- Bloom filters for negative lookups

**State Management**: Deduplication state can grow unbounded. Implement:
- Time-based expiration (TTL) if duplicates only occur within time windows
- Sliding window deduplication (keep last 7 days)
- Periodic archival to cheaper storage

**Distributed Coordination**: In distributed systems, ensure deduplication state is consistent. Use:
- Strongly consistent datastores (DynamoDB with consistent reads)
- Optimistic locking to prevent race conditions
- Partition deduplication state by key to avoid hotspots

### 2.2 Retryability: Handling Transient Failures

#### The Retry Landscape

Distributed systems experience three categories of failures:

1. **Transient failures**: Network timeouts, temporary service unavailability, rate limiting. These resolve within seconds to minutes and benefit from retries.

2. **Permanent failures**: Authentication errors, schema mismatches, invalid input. Retries won't help; these require human intervention or code changes.

3. **Ambiguous failures**: Timeouts where the operation may or may not have succeeded. These are the most challenging—retrying risks duplicates if the operation actually succeeded.

The key insight: **Retries only help transient failures and require idempotent operations to handle ambiguous failures**.

#### Retry Strategies

**Exponential Backoff with Jitter**:

The gold standard for retries. Each attempt waits exponentially longer, with random jitter to prevent thundering herds:

```python
import random
import time

def retry_with_backoff(func, max_attempts=5, base_delay=1, max_delay=60):
    for attempt in range(max_attempts):
        try:
            return func()
        except RetryableException as e:
            if attempt == max_attempts - 1:
                raise  # Exhausted retries

            # Exponential backoff: 1s, 2s, 4s, 8s, 16s
            delay = min(base_delay * (2 ** attempt), max_delay)

            # Add jitter (±10%) to prevent synchronized retries
            jitter = random.uniform(-delay * 0.1, delay * 0.1)

            time.sleep(delay + jitter)
```

The exponential backoff prevents overwhelming struggling services. Jitter prevents retry storms when multiple clients fail simultaneously and retry in lockstep.

**Failure Classification**:

Not all errors warrant retries. Classify exceptions:

```python
RETRYABLE_ERRORS = {
    TimeoutException,
    ServiceUnavailableException,
    RateLimitException,
    ConnectionResetException,
}

PERMANENT_ERRORS = {
    AuthenticationException,
    SchemaValidationException,
    InvalidInputException,
}

def should_retry(exception):
    return type(exception) in RETRYABLE_ERRORS
```

**Timeout Budgets**:

Set both per-attempt and total timeouts:

```python
def retry_with_timeout(func, total_timeout=300, attempt_timeout=30):
    start_time = time.time()

    while time.time() - start_time < total_timeout:
        try:
            return func(timeout=attempt_timeout)
        except TimeoutException:
            continue  # Retry with remaining budget

    raise TimeoutBudgetExhausted()
```

This prevents infinite retry loops while allowing multiple attempts within a bounded time window.

#### Circuit Breakers

When downstream services fail persistently, retries worsen the problem. Circuit breakers prevent cascading failures:

```python
class CircuitBreaker:
    def __init__(self, failure_threshold=5, timeout=60):
        self.failure_count = 0
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.state = 'closed'  # closed, open, half-open
        self.open_time = None

    def call(self, func):
        if self.state == 'open':
            if time.time() - self.open_time > self.timeout:
                self.state = 'half-open'  # Try once
            else:
                raise CircuitOpenException()

        try:
            result = func()
            if self.state == 'half-open':
                self.state = 'closed'  # Success, close circuit
                self.failure_count = 0
            return result
        except Exception as e:
            self.failure_count += 1
            if self.failure_count >= self.failure_threshold:
                self.state = 'open'
                self.open_time = time.time()
            raise
```

The circuit opens after repeated failures, giving the downstream service time to recover. After a timeout, it enters half-open state—allowing one request through to test recovery.

#### Dead-Letter Queues

Some records fail despite retries—malformed data, poison pills, edge cases. Rather than blocking the pipeline, route failures to a dead-letter queue (DLQ):

```python
def process_with_dlq(record, max_retries=3):
    for attempt in range(max_retries):
        try:
            return process(record)
        except Exception as e:
            if attempt == max_retries - 1:
                # Exhausted retries, send to DLQ
                dlq.send({
                    'record': record,
                    'error': str(e),
                    'attempts': max_retries,
                    'timestamp': datetime.utcnow()
                })
                return None  # Continue processing other records
            time.sleep(2 ** attempt)
```

DLQs enable:
- Pipeline progression despite problematic records
- Manual investigation of failures
- Replay after fixes
- Alerting when failure rates exceed thresholds

### 2.3 Exactly-Once Semantics and Deduplication

#### The Three Delivery Guarantees

Distributed systems offer three delivery guarantees:

**At-Most-Once**: Messages may be lost but never duplicated. Achieved by acknowledging before processing. Unacceptable for most data pipelines—data loss is worse than duplicates.

**At-Least-Once**: Messages never lost but may be duplicated. Achieved by acknowledging after processing. If processing succeeds but acknowledgment fails, the message is redelivered. This is the default for most message queues.

**Exactly-Once**: Each message processed exactly once. The holy grail, but expensive to achieve. Requires coordination between processing and acknowledgment.

#### Achieving Exactly-Once

Three approaches exist, with varying trade-offs:

**Approach 1: Transactional Exactly-Once**

Atomically commit both processing results and consumption checkpoint in a single transaction. This is the most robust approach but requires transactional sinks.

Kafka → Flink → PostgreSQL example:
```java
// Flink with exactly-once checkpointing
env.enableCheckpointing(60000, CheckpointingMode.EXACTLY_ONCE);

// Kafka source with transactional reads
KafkaSource<Order> source = KafkaSource.<Order>builder()
    .setProperty("isolation.level", "read_committed")
    .build();

// Transactional sink
JdbcExecutionOptions execOptions = JdbcExecutionOptions.builder()
    .withBatchSize(1000)
    .build();

JdbcConnectionOptions connOptions = new JdbcConnectionOptions.Builder()
    .withUrl("jdbc:postgresql://localhost/db")
    .build();

// Sink writes and offset commits happen atomically
stream.sinkTo(JdbcSink.sink(sql, (ps, order) -> {
    ps.setString(1, order.getId());
    ps.setDouble(2, order.getAmount());
}, execOptions, connOptions));
```

**Approach 2: Idempotent Producer**

Make writes naturally idempotent using business keys. Duplicates overwrite with identical values:

```python
# Spark Structured Streaming with Delta Lake
orders_stream.writeStream \
    .format("delta") \
    .outputMode("append") \
    .option("checkpointLocation", "/tmp/checkpoint") \
    .option("idempotentWrites", "true") \
    .start("/data/orders")
```

Delta Lake's transactional commit protocol combined with deterministic writes achieves exactly-once without explicit deduplication.

**Approach 3: Explicit Deduplication**

Track processed record IDs in external state:

```python
def process_exactly_once(message_id, message_data, conn):
    with conn.cursor() as cursor:
        try:
            # Try to insert dedup record (atomic)
            cursor.execute(
                "INSERT INTO processed (id, ts) VALUES (%s, NOW())",
                (message_id,)
            )
        except IntegrityError:
            # Already processed
            return

        # Process and write output
        result = process(message_data)
        cursor.execute(
            "INSERT INTO orders VALUES (%s, %s, %s)",
            (result['id'], result['amount'], result['date'])
        )

        conn.commit()  # Atomic: both dedup and output
```

#### Window-Based Deduplication

For streaming data, deduplication often occurs within time windows:

```python
from pyspark.sql.functions import row_number, window
from pyspark.sql.window import Window

# Deduplicate within 1-hour tumbling windows
deduplicated = orders_stream \
    .withWatermark("event_timestamp", "1 hour") \
    .withColumn(
        "row_num",
        row_number().over(
            Window.partitionBy("order_id", window("event_timestamp", "1 hour"))
                  .orderBy("event_timestamp")
        )
    ) \
    .filter(col("row_num") == 1) \
    .drop("row_num")
```

This approach bounds state size—only need to track duplicates within the window. Late arrivals beyond allowed lateness are dropped or routed to side outputs.

### 2.4 Schema Management: Enforcement and Evolution

#### Schema-on-Write vs. Schema-on-Read

**Schema-on-Write**: Validate and enforce schema at ingestion time. Reject malformed data before it enters the system.

Advantages:
- Early error detection
- Data quality guarantees
- Simplified downstream processing
- Clear contracts between producers and consumers

Disadvantages:
- Reduced flexibility for exploration
- Schema changes require coordination
- May reject valid edge cases

**Schema-on-Read**: Store data in raw form, interpret schema at query time.

Advantages:
- Maximum flexibility
- Fast ingestion (no validation overhead)
- Supports schema evolution naturally

Disadvantages:
- Errors discovered late (in production queries)
- Every consumer must handle schema variations
- Inconsistent interpretations across teams

**The Medallion Compromise**: Use schema-on-read for bronze (preserve raw data), schema-on-write for silver (enforce quality), and optimized schemas for gold (serve specific use cases).

#### Schema Enforcement Patterns

**Strict Enforcement**:

```python
from pyspark.sql.types import StructType, StructField, StringType, IntegerType

# Define strict schema
orders_schema = StructType([
    StructField("order_id", StringType(), nullable=False),
    StructField("customer_id", StringType(), nullable=False),
    StructField("amount", IntegerType(), nullable=False),
])

# Read with enforcement
df = spark.read \
    .schema(orders_schema) \
    .option("mode", "FAILFAST") \  # Reject on mismatch
    .json("s3://raw/orders/")
```

**Permissive with Error Handling**:

```python
# Capture malformed records
df = spark.read \
    .schema(orders_schema) \
    .option("mode", "PERMISSIVE") \
    .option("columnNameOfCorruptRecord", "_corrupt_record") \
    .json("s3://raw/orders/")

# Route errors to DLQ
df.filter(col("_corrupt_record").isNotNull()) \
    .write.mode("append") \
    .saveAsTable("bronze_errors")

# Process valid records
valid_df = df.filter(col("_corrupt_record").isNull())
```

#### Schema Registry Integration

Schema registries (Confluent, AWS Glue, Azure Schema Registry) centralize schema definitions and enforce compatibility:

```python
from confluent_kafka import SerializingProducer
from confluent_kafka.schema_registry import SchemaRegistryClient
from confluent_kafka.schema_registry.avro import AvroSerializer

schema_registry_client = SchemaRegistryClient({
    'url': 'http://schema-registry:8081'
})

avro_serializer = AvroSerializer(
    schema_registry_client,
    schema_str=order_schema_avro
)

producer = SerializingProducer({
    'bootstrap.servers': 'kafka:9092',
    'value.serializer': avro_serializer
})

# Schema validation happens automatically
producer.produce(topic='orders', value=order_dict)
```

Schema registry enforces compatibility on registration—attempting to register a backward-incompatible schema fails, preventing breaking changes.

#### Contract Evolution Strategies

**Backward Compatibility**: New schema can read data written with old schema. Achieved by:
- Adding optional fields with defaults
- Widening types (int → long)
- Never removing fields

**Forward Compatibility**: Old schema can read data written with new schema. Achieved by:
- Only adding fields (old readers ignore them)
- Never making fields required

**Full Compatibility**: Both backward and forward compatible. Severely restricts changes—essentially limited to adding optional fields with defaults.

**Managing Breaking Changes**:

When breaking changes are unavoidable:

1. Version the schema explicitly (`orders_v1`, `orders_v2`)
2. Run both versions in parallel during migration period
3. Provide migration tools for consumers
4. Sunset old version after migration window (e.g., 90 days)
5. Monitor adoption rate via instrumentation

### 2.5 Partitioning and Compaction

#### Partitioning Strategies

Partitioning is the single most impactful query optimization technique. The goal: enable partition pruning—skipping irrelevant data based on filter predicates.

**Time-Based Partitioning**:

Most common for event and log data. Partition by date, hour, or minute:

```python
# Hive-style partitioning
events.write \
    .partitionBy("date", "hour") \
    .parquet("s3://lake/events/")

# Physical layout:
# s3://lake/events/date=2025-10-09/hour=14/part-0000.parquet
# s3://lake/events/date=2025-10-09/hour=15/part-0001.parquet
```

Query engines automatically prune:
```sql
SELECT COUNT(*) FROM events
WHERE date = '2025-10-09' AND hour = 14;
-- Only scans s3://lake/events/date=2025-10-09/hour=14/
```

**Hash Partitioning**:

Ensures even data distribution for high-cardinality keys:

```python
# Add hash-based bucket column
num_buckets = 100
customers = customers.withColumn(
    "bucket",
    (hash(col("customer_id")) % num_buckets).cast("int")
)

customers.write \
    .partitionBy("bucket") \
    .parquet("s3://lake/customers/")
```

Queries filtering on `customer_id` prune to a single bucket (1% of data).

**Iceberg Hidden Partitioning**:

Iceberg supports partition transforms without exposing partition columns:

```sql
CREATE TABLE events (
    event_id STRING,
    user_id BIGINT,
    event_timestamp TIMESTAMP
)
USING iceberg
PARTITIONED BY (
    days(event_timestamp),      -- Time partition
    bucket(16, user_id)           -- Hash partition
);
```

Users query `event_timestamp` directly—Iceberg automatically applies partition pruning without requiring date arithmetic.

#### The Small Files Problem

Streaming ingestion creates thousands of small files (one per micro-batch). Small files degrade performance:

- Each file incurs metadata overhead (parquet footer, S3 list API call)
- Query engines perform poorly with 10,000 files vs. 10 files
- Cloud storage charges per-request fees

**Compaction Strategy**:

Periodically consolidate small files into optimally-sized files (128MB-1GB):

```sql
-- Delta Lake OPTIMIZE
OPTIMIZE orders
WHERE date >= current_date() - INTERVAL 7 DAYS
ZORDER BY (customer_id, order_date);
```

Compaction is I/O intensive (rewrites data), so schedule during low-usage periods or compact only recent partitions.

**Prevention via Optimized Writes**:

Configure streaming jobs to write larger files:

```python
spark.conf.set("spark.databricks.delta.optimizeWrite.enabled", "true")
spark.conf.set("spark.sql.files.maxRecordsPerFile", 1000000)

# Repartition before writing
events.repartition(10).write.format("delta").save("/data/events")
```

This reduces compaction frequency by writing appropriately-sized files upfront.

---

## Chapter 3: Architecture Patterns

### 3.1 Medallion Architecture: Bronze, Silver, and Gold

The medallion architecture is the dominant pattern for organizing data lakehouses. It implements progressive refinement across three layers, each serving distinct purposes.

#### Bronze Layer: The Raw Landing Zone

**Purpose**: Preserve data in original form for auditability and reprocessing.

**Characteristics**:
- Minimal transformation (add ingestion metadata only)
- Append-only storage
- Schema-on-read flexibility
- Often stored in original format (JSON, CSV, Avro)

**Example Bronze Ingestion**:

```python
# Kafka → Bronze Delta Table
raw_stream = spark.readStream \
    .format("kafka") \
    .option("subscribe", "orders") \
    .load() \
    .selectExpr(
        "CAST(key AS STRING) as order_id",
        "CAST(value AS STRING) as payload",
        "topic",
        "partition",
        "offset",
        "timestamp as kafka_timestamp"
    ) \
    .withColumn("ingestion_time", current_timestamp())

# Write to bronze (preserve everything)
raw_stream.writeStream \
    .format("delta") \
    .outputMode("append") \
    .option("checkpointLocation", "/checkpoint/bronze_orders") \
    .start("/bronze/orders")
```

**Bronze Retention**: Typically shorter (90 days to 1 year) since silver layer contains cleaned version. However, compliance requirements may mandate longer retention.

#### Silver Layer: Cleaned and Conformed

**Purpose**: Provide high-quality, validated data ready for analytics and ML.

**Characteristics**:
- Schema enforced (schema-on-write)
- Deduplicated on business keys
- Type conversions and standardization
- PII handling (masking, encryption, classification)
- Business key constraints
- Slowly changing dimension (SCD) tracking

**Example Bronze → Silver Transformation**:

```python
from pyspark.sql.functions import col, from_json, to_timestamp
from pyspark.sql.types import StructType, StructField, StringType, DoubleType

# Define silver schema
silver_schema = StructType([
    StructField("order_id", StringType(), nullable=False),
    StructField("customer_id", StringType(), nullable=False),
    StructField("amount", DoubleType(), nullable=False),
    StructField("currency", StringType(), nullable=False),
    StructField("order_timestamp", TimestampType(), nullable=False)
])

# Bronze → Silver pipeline
bronze = spark.read.format("delta").load("/bronze/orders")

silver = bronze \
    .select(from_json(col("payload"), silver_schema).alias("data")) \
    .select("data.*") \
    .withColumn("order_timestamp", to_timestamp("order_timestamp")) \
    .withColumn("amount", col("amount").cast("decimal(10,2)")) \
    .dropDuplicates(["order_id"]) \  # Deduplication
    .filter(col("amount") > 0) \      # Business rule validation
    .withColumn("processed_at", current_timestamp())

# Write to silver with merge (upsert)
from delta.tables import DeltaTable

silver_table = DeltaTable.forPath(spark, "/silver/orders")

silver_table.alias("target").merge(
    silver.alias("source"),
    "target.order_id = source.order_id"
).whenMatchedUpdateAll() \
 .whenNotMatchedInsertAll() \
 .execute()
```

**Silver Quality Checks**:

```python
# Add data quality validation
silver_validated = silver \
    .withColumn("is_valid",
        (col("order_id").isNotNull()) &
        (col("customer_id").isNotNull()) &
        (col("amount") > 0)
    )

# Route invalid records to quarantine
silver_validated.filter(~col("is_valid")) \
    .write.mode("append") \
    .format("delta") \
    .save("/quarantine/orders")

# Pass valid records to silver
silver_clean = silver_validated.filter(col("is_valid")).drop("is_valid")
```

#### Gold Layer: Curated for Consumption

**Purpose**: Business-ready datasets optimized for specific consumption patterns.

**Characteristics**:
- Pre-aggregated metrics and KPIs
- Dimensional models (star schemas)
- Denormalized for query performance
- Heavily partitioned and indexed
- Multiple gold tables for different use cases

**Example Silver → Gold Aggregation**:

```python
# Daily sales aggregates (Gold)
from pyspark.sql.functions import sum, avg, count, min, max

daily_sales = spark.read.format("delta").load("/silver/orders") \
    .withColumn("order_date", to_date("order_timestamp")) \
    .groupBy("order_date", "currency") \
    .agg(
        count("order_id").alias("total_orders"),
        sum("amount").alias("total_revenue"),
        avg("amount").alias("avg_order_value"),
        min("amount").alias("min_order"),
        max("amount").alias("max_order"),
        count_distinct("customer_id").alias("unique_customers")
    )

# Write partitioned by date for efficient queries
daily_sales.write \
    .format("delta") \
    .mode("overwrite") \
    .partitionBy("order_date") \
    .save("/gold/daily_sales")
```

**Gold Dimensional Model Example**:

```python
# Fact table: order line items
fact_orders = spark.read.format("delta").load("/silver/orders") \
    .join(dim_customers, "customer_id") \
    .join(dim_products, "product_id") \
    .join(dim_dates, to_date("order_timestamp") == col("date")) \
    .select(
        col("date_key").alias("order_date_key"),
        col("customer_key"),
        col("product_key"),
        col("order_id"),
        col("quantity"),
        col("unit_price"),
        col("amount").alias("total_amount")
    )

fact_orders.write \
    .format("delta") \
    .mode("append") \
    .partitionBy("order_date_key") \
    .save("/gold/fact_orders")
```

#### Medallion Trade-offs

**Advantages**:
- Clear separation of concerns (raw, clean, curated)
- Each layer optimized for its purpose
- Raw data preserved for debugging and replay
- Multiple consumption patterns supported

**Disadvantages**:
- Data duplication increases storage costs (often 2-3x)
- End-to-end latency accumulates across layers
- More orchestration complexity
- Lineage tracking essential

**When to Skip Layers**: Small, simple pipelines may collapse layers. A real-time dashboard might go directly from streaming source to aggregates (bronze → gold) when latency is critical and data quality is high.

### 3.2 Batch vs. Streaming: The Continuum

Modern data processing exists on a spectrum from per-event streaming to daily batch. The optimal point depends on latency requirements, cost constraints, and operational complexity.

#### The Processing Continuum

```
Per-Event      Microbatch       Mini-Batch       Hourly        Daily Batch
(Streaming)    (10s-5min)       (15min-1hr)      Batch         (ETL)
  |              |                |                |              |
  ms-sec        sec-min          min-hr           hours          days
  latency       latency          latency          latency        latency
```

**Per-Event Streaming** (Latency: milliseconds to seconds):
- Process each event individually
- Use cases: Fraud detection, alerting, personalization
- Technologies: Flink, Kafka Streams, Spark Structured Streaming (continuous mode)
- Cost: Highest (continuous resource consumption)
- Complexity: Highest (state management, watermarks, exactly-once)

**Microbatch** (Latency: 10 seconds to 5 minutes):
- Process small batches frequently
- Use cases: Operational dashboards, near-real-time analytics
- Technologies: Spark Structured Streaming (trigger interval), Flink mini-batches
- Cost: High (frequent jobs)
- Complexity: Medium

**Mini-Batch** (Latency: 15 minutes to 1 hour):
- Larger batches, less frequent
- Use cases: Hourly rollups, incremental loads
- Technologies: Spark batch jobs, Airflow-scheduled tasks
- Cost: Medium
- Complexity: Low

**Daily Batch** (Latency: hours to days):
- Traditional ETL pattern
- Use cases: Daily reports, data warehouse loads
- Technologies: Spark, dbt, SQL stored procedures
- Cost: Lowest (resource spikes during job execution)
- Complexity: Lowest

#### Decision Framework

**Start with Latency Requirements**:

| Use Case | Latency SLA | Recommended Mode | Typical Batch Size |
|----------|-------------|------------------|-------------------|
| Fraud detection | < 1 second | Streaming | 1-10 events |
| Real-time personalization | < 5 seconds | Streaming | 10-100 events |
| Operational dashboard | < 5 minutes | Microbatch | 1K-10K events |
| Hourly KPI updates | < 1 hour | Mini-batch | 100K-1M events |
| Daily reporting | < 24 hours | Batch | Millions+ events |

**Factor in Cost**:

Streaming infrastructure runs continuously, consuming resources 24/7. Batch jobs spike during execution but idle otherwise. For a pipeline processing 1B events/day:

- **Streaming** (continuous): 100 CPU cores × 24 hrs = 2,400 core-hours/day
- **Hourly batch**: 200 CPU cores × 15 min/hr × 24 hrs = 1,200 core-hours/day (50% savings)
- **Daily batch**: 1,000 CPU cores × 1 hr = 1,000 core-hours/day (58% savings)

If business can tolerate hourly latency, batch processing offers significant savings.

**Consider Operational Complexity**:

| Aspect | Streaming | Microbatch | Batch |
|--------|-----------|------------|-------|
| Debugging | Hard (state, watermarks) | Medium | Easy (bounded input) |
| Testing | Complex (time semantics) | Medium | Straightforward |
| Recovery | Complex (checkpoints) | Medium | Simple (rerun job) |
| Monitoring | Many metrics | Medium | Few metrics |
| Scaling | Dynamic, complex | Medium | Simple (vertical) |

Teams without streaming expertise often achieve better results with well-tuned batch jobs than poorly-configured streaming.

#### Hybrid Lambda Architecture

Some systems combine fast approximate results (speed layer) with accurate batch corrections (batch layer):

```python
# Speed layer: 30-second microbatch (may have duplicates)
speed_layer = spark.readStream \
    .format("kafka") \
    .option("subscribe", "events") \
    .load() \
    .groupBy(window("timestamp", "5 minutes"), "user_id") \
    .count()

speed_layer.writeStream \
    .format("delta") \
    .outputMode("update") \
    .option("checkpointLocation", "/checkpoint/speed") \
    .start("/speed/user_activity")

# Batch layer: Hourly deduplication and correction
batch_layer = spark.read \
    .format("delta") \
    .load("/bronze/events") \
    .filter(col("timestamp") >= current_timestamp() - interval("1 hour")) \
    .dropDuplicates(["event_id"]) \
    .groupBy(window("timestamp", "5 minutes"), "user_id") \
    .count()

batch_layer.write \
    .format("delta") \
    .mode("overwrite") \
    .save("/batch/user_activity")

# Serving layer: Merge speed and batch
merged = speed_layer.union(batch_layer) \
    .groupBy("window", "user_id") \
    .agg(max("count").alias("count"))  # Batch overrides speed
```

This pattern provides both low latency (speed layer available in seconds) and correctness (batch layer fixes errors hourly).

### 3.3 Dimensional Modeling for Analytics

Dimensional modeling structures analytical data into fact tables (measurements) and dimension tables (context), optimizing for query performance and business comprehension.

#### Star Schema Fundamentals

**Fact Table**: Contains measurements at specific grain (one row per event/transaction):

```sql
CREATE TABLE fact_orders (
    -- Surrogate key
    order_key BIGINT PRIMARY KEY,

    -- Foreign keys to dimensions
    order_date_key INT,
    customer_key INT,
    product_key INT,

    -- Degenerate dimensions (IDs with no dimension table)
    order_id STRING,

    -- Additive measures (can sum across dimensions)
    quantity INT,
    unit_price DECIMAL(10,2),
    total_amount DECIMAL(10,2),

    -- Non-additive measures (averages, ratios)
    discount_percent DECIMAL(5,2),

    -- Metadata
    created_at TIMESTAMP
)
PARTITIONED BY (order_date_key);
```

**Dimension Table**: Contains descriptive attributes:

```sql
CREATE TABLE dim_customer (
    -- Surrogate key (auto-increment)
    customer_key INT PRIMARY KEY,

    -- Natural key (business identifier)
    customer_id STRING NOT NULL,

    -- Attributes
    customer_name STRING,
    email STRING,
    customer_segment STRING,  -- 'premium', 'standard', 'basic'

    -- Geographic hierarchy
    city STRING,
    state STRING,
    country STRING,
    region STRING,

    -- SCD Type 2 tracking
    effective_date DATE,
    expiration_date DATE,
    is_current BOOLEAN,
    version INT
);
```

#### Slowly Changing Dimensions (SCD)

Business entities change over time. How do we track this history?

**SCD Type 1: Overwrite (No History)**:

```sql
-- Customer moves; we don't care about old address
UPDATE dim_customer
SET city = 'San Francisco', state = 'CA'
WHERE customer_id = 'CUST-123';
```

Use when historical attribute values don't matter (corrections, standardizations).

**SCD Type 2: New Row (Track Full History)**:

```sql
-- Customer upgrades to premium; track when
UPDATE dim_customer
SET is_current = FALSE, expiration_date = CURRENT_DATE - 1
WHERE customer_id = 'CUST-123' AND is_current = TRUE;

INSERT INTO dim_customer (
    customer_key, customer_id, customer_name, customer_segment,
    effective_date, expiration_date, is_current, version
) VALUES (
    102, 'CUST-123', 'Jane Doe', 'premium',
    CURRENT_DATE, '9999-12-31', TRUE, 2
);
```

Now `fact_orders` joins to the customer_key, preserving which segment the customer was in at order time. Point-in-time queries work correctly:

```sql
-- Orders by customer segment as of June 15, 2025
SELECT c.customer_segment, SUM(f.total_amount)
FROM fact_orders f
JOIN dim_date d ON f.order_date_key = d.date_key
JOIN dim_customer c ON f.customer_key = c.customer_key
WHERE d.date = '2025-06-15'
  AND c.effective_date <= '2025-06-15'
  AND c.expiration_date >= '2025-06-15'
GROUP BY c.customer_segment;
```

**SCD Type 6: Hybrid (Current + Previous)**:

Store both current and previous value in same row:

```sql
ALTER TABLE dim_customer
ADD COLUMN current_segment STRING,
ADD COLUMN previous_segment STRING;
```

Allows queries like "customers who downgraded from premium" without joins.

#### Building Dimensional Models

**Step 1: Choose Grain**:

The most important decision. Grain = what one row represents.

- Order header grain: One row per order
- Order line item grain: One row per product on order
- Daily snapshot grain: One row per product per day

Finer grain enables more flexible analysis but increases row count.

**Step 2: Identify Dimensions**:

What describes the measurement? Common dimensions:
- Time (dim_date, dim_time)
- Location (dim_store, dim_warehouse)
- Product (dim_product, dim_product_category)
- Customer (dim_customer)

**Step 3: Identify Facts (Measures)**:

What are we measuring?
- Additive: Can sum across all dimensions (quantity, amount)
- Semi-additive: Can sum across some dimensions (account balance—sum across accounts but not time)
- Non-additive: Can't sum meaningfully (ratios, percentages, unit prices)

**Step 4: Build Dimension Tables**:

```python
# Build customer dimension with SCD Type 2
from pyspark.sql.functions import col, current_date, lit

current_customers = spark.read.table("silver.customers") \
    .filter(col("is_active") == True)

existing_dim = spark.read.table("gold.dim_customer") \
    .filter(col("is_current") == True)

# Detect changes (compare natural key attributes)
changes = current_customers.join(
    existing_dim,
    current_customers.customer_id == existing_dim.customer_id,
    "left"
).filter(
    (col("current.customer_name") != col("existing.customer_name")) |
    (col("current.customer_segment") != col("existing.customer_segment"))
)

# Expire old records
dim_table = DeltaTable.forName(spark, "gold.dim_customer")
dim_table.update(
    condition = col("customer_id").isin([r.customer_id for r in changes.collect()]) & col("is_current"),
    set = {
        "is_current": lit(False),
        "expiration_date": current_date() - 1
    }
)

# Insert new versions
new_versions = changes.select(
    col("customer_id"),
    col("customer_name"),
    col("customer_segment"),
    current_date().alias("effective_date"),
    lit("9999-12-31").cast("date").alias("expiration_date"),
    lit(True).alias("is_current"),
    (col("version") + 1).alias("version")
).withColumn("customer_key", monotonically_increasing_id())

new_versions.write.format("delta").mode("append").saveAsTable("gold.dim_customer")
```

**Step 5: Build Fact Table**:

```python
# Join silver data with dimensions to get surrogate keys
orders = spark.read.table("silver.orders")
dim_customer = spark.read.table("gold.dim_customer").filter(col("is_current"))
dim_product = spark.read.table("gold.dim_product")
dim_date = spark.read.table("gold.dim_date")

fact_orders = orders \
    .join(dim_customer, orders.customer_id == dim_customer.customer_id) \
    .join(dim_product, orders.product_id == dim_product.product_id) \
    .join(dim_date, to_date(orders.order_timestamp) == dim_date.date) \
    .select(
        dim_date.date_key.alias("order_date_key"),
        dim_customer.customer_key,
        dim_product.product_key,
        orders.order_id,
        orders.quantity,
        orders.unit_price,
        orders.total_amount
    )

fact_orders.write \
    .format("delta") \
    .mode("append") \
    .partitionBy("order_date_key") \
    .saveAsTable("gold.fact_orders")
```

#### Query Patterns

Dimensional models optimize for aggregation queries with filters:

```sql
-- Monthly sales by customer segment and product category
SELECT
    d.year,
    d.month,
    c.customer_segment,
    p.product_category,
    COUNT(DISTINCT f.order_id) as order_count,
    SUM(f.quantity) as total_quantity,
    SUM(f.total_amount) as revenue
FROM fact_orders f
JOIN dim_date d ON f.order_date_key = d.date_key
JOIN dim_customer c ON f.customer_key = c.customer_key
JOIN dim_product p ON f.product_key = p.product_key
WHERE d.year = 2025 AND d.quarter IN (3, 4)
GROUP BY d.year, d.month, c.customer_segment, p.product_category
ORDER BY revenue DESC;
```

Performance characteristics:
- Partition pruning on date reduces scan
- Surrogate key joins (integers) are fast
- Denormalized dimensions eliminate nested joins
- BI tools generate these queries automatically

### 3.4 CQRS: Separating Read and Write Models

Command Query Responsibility Segregation (CQRS) separates write operations (commands) from read operations (queries) using different data models optimized for each purpose.

#### The CQRS Architecture

```
┌─────────────┐         ┌──────────────┐         ┌─────────────┐
│  Write      │         │  Event Bus   │         │  Read       │
│  Model      │ ──────> │  (Kafka)     │ ──────> │  Models     │
│ (Normalized)│ Events  └──────────────┘ Events  │(Denormalized)│
└─────────────┘                                   └─────────────┘
      │                                                  │
      │ Optimized for:                                  │ Optimized for:
      │ - Consistency                                   │ - Query performance
      │ - Validation                                    │ - Specific use cases
      │ - Business rules                                │ - Denormalization
      │ - ACID transactions                             │ - Caching
      └─────────────                                    └─────────────
```

#### Why CQRS?

**Problem**: Normalized write models slow down read queries. A customer profile query might join:
- customers table
- orders table
- order_line_items table
- products table
- addresses table
- payment_methods table

That's 6 joins for a single customer view. At scale, this kills performance.

**Solution**: Maintain separate read models—denormalized projections optimized for specific queries.

#### Write Model: Normalized and Authoritative

```python
# Write model (PostgreSQL or similar)
class Order:
    """Normalized write model enforcing business rules"""
    def __init__(self, order_id, customer_id):
        self.order_id = order_id
        self.customer_id = customer_id
        self.status = 'pending'
        self.line_items = []
        self.events = []

    def add_line_item(self, product_id, quantity, price):
        # Validate business rules
        if quantity <= 0:
            raise ValueError("Quantity must be positive")

        line_item = OrderLineItem(
            order_id=self.order_id,
            product_id=product_id,
            quantity=quantity,
            price=price
        )
        self.line_items.append(line_item)

        # Emit domain event
        self.events.append({
            'type': 'OrderLineItemAdded',
            'order_id': self.order_id,
            'product_id': product_id,
            'quantity': quantity,
            'price': price,
            'timestamp': datetime.utcnow().isoformat()
        })

    def confirm(self):
        if self.status != 'pending':
            raise ValueError("Only pending orders can be confirmed")

        self.status = 'confirmed'

        # Emit event
        self.events.append({
            'type': 'OrderConfirmed',
            'order_id': self.order_id,
            'timestamp': datetime.utcnow().isoformat()
        })
```

#### Event Publishing

After modifying the write model, publish events to an event bus:

```python
def handle_create_order(command, event_publisher):
    # Apply business logic
    order = Order(command['order_id'], command['customer_id'])
    for item in command['line_items']:
        order.add_line_item(item['product_id'], item['quantity'], item['price'])

    # Persist to write database
    db.save(order)

    # Publish events for read model projections
    event_publisher.publish(order.order_id, order.events)
```

#### Read Model 1: Customer Summary

```python
# Denormalized read model: customer_summary
{
    "customer_id": "CUST-123",
    "name": "Jane Doe",
    "email": "jane@example.com",
    "total_orders": 47,
    "lifetime_value": 12847.50,
    "avg_order_value": 273.35,
    "last_order_date": "2025-10-01",
    "favorite_categories": ["Electronics", "Books"],
    "purchase_history": [
        {"product_id": "PROD-456", "name": "Laptop", "quantity": 1},
        {"product_id": "PROD-789", "name": "Mouse", "quantity": 2}
    ]
}
```

All information needed for customer profile view in a single document—no joins required.

#### Read Model 2: Order History Timeline

```python
# Optimized for "recent orders" timeline queries
{
    "customer_id": "CUST-123",
    "orders": [
        {
            "order_id": "ORD-001",
            "order_date": "2025-10-08",
            "status": "shipped",
            "items": [
                {"product": "Laptop", "quantity": 1, "price": 1299.99}
            ],
            "total": 1299.99
        },
        # ... more orders
    ]
}
```

#### Event-Driven Projection

Read models subscribe to events and update asynchronously:

```python
from kafka import KafkaConsumer
from delta.tables import DeltaTable

class CustomerSummaryProjection:
    """Maintains customer_summary read model"""

    def __init__(self):
        self.consumer = KafkaConsumer(
            'order_events',
            bootstrap_servers=['kafka:9092'],
            group_id='customer_summary_projection'
        )

    def project(self):
        for message in self.consumer:
            event = json.loads(message.value)

            if event['type'] == 'OrderConfirmed':
                self._update_customer_stats(event)
            elif event['type'] == 'OrderLineItemAdded':
                self._update_purchase_history(event)

    def _update_customer_stats(self, event):
        # Update customer summary (increment total_orders, etc.)
        delta_table = DeltaTable.forPath(spark, "/read-models/customer_summary")

        delta_table.update(
            condition = f"customer_id = '{event['customer_id']}'",
            set = {
                "total_orders": "total_orders + 1",
                "last_order_date": f"'{event['timestamp']}'"
            }
        )
```

#### Querying Read Models

```python
# REST API queries read models directly (fast!)
@app.route('/api/customers/<customer_id>/summary')
def get_customer_summary(customer_id):
    # Query denormalized read model
    summary = spark.read.table("read_models.customer_summary") \
        .filter(col("customer_id") == customer_id) \
        .first()

    return jsonify(summary.asDict())
```

Query latency drops from seconds (6-table join) to milliseconds (single table lookup).

#### Trade-offs

**Benefits**:
- 10-100x query performance improvement
- Read and write workloads scale independently
- Multiple read models for different use cases
- Simplified queries (no complex joins)

**Drawbacks**:
- Eventual consistency (read models lag behind writes)
- Operational complexity (event bus, projections)
- Storage overhead (data duplicated)
- Development effort (maintain both sides)

**When to Use CQRS**:

Use when:
- Read/write ratio > 10:1
- Read queries require complex joins
- Need to support multiple query patterns
- Different scaling needs for reads vs. writes

Avoid when:
- Strong consistency required for all reads
- Simple CRUD application
- Small scale where overhead isn't justified
- Team lacks event-driven expertise

---

**End of Part 1**

This concludes the foundational chapters covering modern data engineering principles, core patterns (idempotency, retryability, schema management, partitioning), and essential architecture patterns (medallion, batch-streaming continuum, dimensional modeling, CQRS).

**Part 2** will cover advanced topics including streaming patterns, data quality and governance, advanced transformations, and real-world case studies.

**Part 3** will explore operational excellence, cost optimization, disaster recovery, and emerging trends in the data engineering landscape.

---

## **Part 2: Data Lifecycle Patterns (Chapters 4-7)**

---

## Chapter 4: Ingestion Patterns

Data ingestion is the first critical stage of the data lifecycle, where data enters the platform from diverse sources. The patterns and approaches vary dramatically based on source characteristics, latency requirements, and operational constraints. This chapter explores proven patterns for ingesting data reliably and efficiently.

### 4.1 Introduction to Ingestion Challenges

Modern data platforms must ingest data from hundreds or thousands of sources with wildly different characteristics:

**Source Diversity**: Relational databases (PostgreSQL, MySQL, Oracle), SaaS applications (Salesforce, Stripe, HubSpot), streaming platforms (Kafka, Kinesis), file systems (SFTP, S3), and custom APIs all require different ingestion strategies.

**Volume and Velocity**: Event streams may produce millions of events per second, while batch exports arrive once daily. Some sources trickle data continuously; others burst irregularly.

**Reliability Requirements**: Financial transactions demand exactly-once guarantees. Analytics pipelines tolerate at-least-once delivery with downstream deduplication. Monitoring systems accept at-most-once for speed.

**Latency Expectations**: Fraud detection needs sub-second ingestion. Operational dashboards require minutely freshness. Daily reports tolerate batch latency.

The challenge: build ingestion systems that adapt to these varying requirements while maintaining reliability, observability, and cost-efficiency.

### 4.2 File-Based Ingestion: Micro-Batch Pattern

Many systems—ERP, CRM, legacy applications—export data as files dropped to shared storage. Traditional daily batch processing is too slow; processing files individually is inefficient. The micro-batch pattern strikes the balance.

**Intent**: Ingest data from files dropped into cloud storage using small, frequent batch windows to balance latency, cost, and reliability.

**Problem**: Large daily batches create high latency and overwhelm downstream systems. Processing files individually wastes resources on cold starts and compute spin-up. Files arrive irregularly throughout the day, and downstream systems need data fresher than daily batches provide.

**Solution**: Use event-driven micro-batch processing triggered by file arrival notifications. Storage systems emit events on file creation (S3 Event Notifications, GCS Object Change Notifications). Events trigger processing functions or queue batch jobs (Lambda, Cloud Functions, Airflow sensor). Files are grouped into micro-batches by time window (5min, 15min, hourly) or count threshold. Each micro-batch processes multiple files atomically with checkpointing.

**Implementation Example**:

```python
# S3 Event Trigger → Lambda → Micro-Batch Processing
import boto3
from datetime import datetime, timedelta

def lambda_handler(event, context):
    """
    Triggered by S3 events, accumulates files into micro-batches
    """
    s3 = boto3.client('s3')

    # Extract file info from S3 event
    for record in event['Records']:
        bucket = record['s3']['bucket']['name']
        key = record['s3']['object']['key']

        # Add to processing queue
        queue_file_for_batch(bucket, key)

    # Check if batch threshold reached
    batch = get_pending_batch()
    if len(batch) >= BATCH_SIZE or batch_age() > BATCH_TIMEOUT:
        process_batch(batch)

def process_batch(file_list):
    """
    Process accumulated files as micro-batch
    """
    from pyspark.sql import SparkSession

    spark = SparkSession.builder.appName("microbatch").getOrCreate()

    # Read all files in batch
    df = spark.read.csv([f"s3://{bucket}/{key}" for bucket, key in file_list])

    # Validate and transform
    df_validated = df.filter(col("order_id").isNotNull())

    # Write to bronze layer with checkpoint
    df_validated.write \
        .format("delta") \
        .mode("append") \
        .save("s3://bronze/orders/")

    # Mark files as processed
    checkpoint_batch(file_list)
```

**Key Considerations**:

*Batching Strategy*: Time-based (process every 15 minutes), count-based (process when 50 files accumulate), size-based (process when 100MB collected), or hybrid (whichever comes first).

*Error Handling*: Failed batches must not block subsequent batches. Route problematic files to dead-letter queues. Implement exponential backoff for transient failures.

*Idempotency*: Track processed files in checkpoint store (DynamoDB, database table). If processing fails and retries, avoid duplicate ingestion by checking processed file list.

**Known Uses**: A retail company ingesting POS transaction exports from 500 stores, each dropping CSV files hourly, used 15-minute micro-batches to reduce data availability from next-day to under 30 minutes. S3 events plus Glue eliminated polling costs entirely.

### 4.3 Streaming Ingestion with Kafka and Kinesis

Modern applications generate continuous streams of events that must be ingested with minimal latency for real-time dashboards, fraud detection, and operational monitoring. Streaming ingestion provides the foundation for event-driven architectures.

**Intent**: Continuously ingest data from streaming platforms (Kafka, Kinesis, Pub/Sub) with low latency, maintaining ordering and delivery guarantees.

**Problem**: Batch processing introduces hours of delay. Direct database writes don't scale and create tight coupling. Need scalable, reliable ingestion for high-volume event streams while handling ordering, failures, backpressure, and schema evolution.

**Architecture**:

```
Event Sources → Streaming Platform → Consumer Group → Lakehouse
  (Apps, IoT)     (Kafka, Kinesis)    (Flink, Spark)    (Delta, Iceberg)
```

**Key Components**:

*Producer*: Applications publish events to topics/streams with partition keys for ordering.

*Streaming Platform*: Kafka, Kinesis, or Pub/Sub provides durable, ordered log with horizontal scalability via partitioning.

*Consumer Group*: Distributed consumers process partitions in parallel with checkpointing for fault tolerance.

*State Management*: Track consumer offsets and watermarks for exactly-once processing.

*Sink*: Write to lakehouse (Delta, Iceberg, Hudi), warehouse (Snowflake, BigQuery), or database.

**Implementation Example**:

```python
# Kafka → Spark Structured Streaming → Delta Lake
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, from_json, current_timestamp

spark = SparkSession.builder \
    .appName("streaming-ingest") \
    .config("spark.sql.streaming.stateStore.providerClass",
            "com.databricks.sql.streaming.state.RocksDBStateStoreProvider") \
    .getOrCreate()

# Read from Kafka
raw_stream = spark.readStream \
    .format("kafka") \
    .option("kafka.bootstrap.servers", "kafka:9092") \
    .option("subscribe", "transactions") \
    .option("startingOffsets", "latest") \
    .load()

# Parse JSON and validate
from pyspark.sql.types import StructType, StructField, StringType, DecimalType, TimestampType

schema = StructType([
    StructField("transaction_id", StringType(), nullable=False),
    StructField("customer_id", StringType(), nullable=False),
    StructField("amount", DecimalType(18,2), nullable=False),
    StructField("timestamp", TimestampType(), nullable=False)
])

transactions = raw_stream \
    .selectExpr("CAST(value AS STRING) as json") \
    .select(from_json(col("json"), schema).alias("data")) \
    .select("data.*") \
    .withColumn("ingestion_timestamp", current_timestamp())

# Write to Delta Lake with exactly-once semantics
query = transactions.writeStream \
    .format("delta") \
    .outputMode("append") \
    .option("checkpointLocation", "s3://checkpoints/transactions/") \
    .option("idempotentWrites", "true") \
    .trigger(processingTime="30 seconds") \
    .start("s3://lakehouse/bronze/transactions")

query.awaitTermination()
```

**Delivery Guarantees**:

*At-Most-Once*: Fast but may lose data. Acknowledge before processing. Unacceptable for most pipelines.

*At-Least-Once*: May produce duplicates. Acknowledge after processing. Default for most message queues. Requires idempotent consumers.

*Exactly-Once*: Each event processed exactly once. Most expensive. Requires transactional writes + checkpointing (Flink, Kafka Streams with transactional sinks).

**Known Uses**:

- Ride-sharing platform ingesting GPS location updates from millions of drivers: Kafka + Flink processing 2M events/sec with <500ms latency enabled live driver positioning and dynamic pricing.

- E-commerce clickstream: Kinesis + Lambda for real-time recommendations plus Kinesis + Firehose to S3 for batch analytics achieved <2s click-to-recommendation latency.

- Financial trading platform: Kafka Streams with exactly-once semantics prevented duplicate order processing and ensured regulatory compliance.

### 4.4 Watermarking and Late Arrival Handling

Streaming systems face a fundamental challenge: events arrive out of order. A user action at 10:00 AM might reach the system at 10:05 AM due to network delays, device offline periods, or clock skew. Without careful handling, this causes incorrect aggregations and lost events.

**Watermarking** solves this by tracking event-time progress and deciding when to close time windows.

**Watermark Definition**: A threshold timestamp below which all events are assumed to have arrived. The watermark advances as new events arrive, typically set as: `watermark = max(event_time_seen) - allowed_lateness`.

**Implementation**:

```python
from pyspark.sql.functions import window, count

# Define 5-minute tumbling windows with 10-minute watermark
events_with_watermark = events_stream \
    .withWatermark("event_timestamp", "10 minutes") \
    .groupBy(
        window(col("event_timestamp"), "5 minutes"),
        col("user_id")
    ) \
    .agg(count("*").alias("event_count"))

# Events more than 10 minutes late are dropped
# Windows close 10 minutes after watermark passes window end
```

**Late Arrival Strategies**:

*Drop Late Events*: Simplest approach. Events arriving after watermark are discarded. Acceptable when data completeness isn't critical (monitoring, sampling).

*Side Output*: Route late events to separate output stream for offline reprocessing or reconciliation.

```python
# Flink example with side outputs
late_data_output_tag = OutputTag("late-data", TypeInformation.of(Event.class))

val stream = events
  .assignTimestampsAndWatermarks(
    WatermarkStrategy
      .forBoundedOutOfOrderness(Duration.ofMinutes(10))
  )
  .keyBy(_.userId)
  .window(TumblingEventTimeWindows.of(Time.minutes(5)))
  .allowedLateness(Time.minutes(5))  // Accept late data for 5 more minutes
  .sideOutputLateData(late_data_output_tag)
  .reduce(_ + _)

val lateDataStream = stream.getSideOutput(late_data_output_tag)
```

*Update Previous Windows*: Allow windows to be updated when late data arrives. Requires mutable sinks and complicates downstream processing.

*Reprocessing*: Periodically recompute windows including late data. Eventual consistency model suitable for analytics where final accuracy matters more than immediate completeness.

**Trade-offs**:

- Aggressive watermarks (short lateness window): Low latency but may drop valid late events
- Conservative watermarks (long lateness window): Higher completeness but increased state size and delayed results
- No watermark: Unbounded state growth, windows never close

**Key Insight**: Choose watermark based on percentiles of observed late-data delay. If 99% of events arrive within 5 minutes, a 10-minute watermark provides safety margin while bounding latency.

### 4.5 API Pull Ingestion Patterns

SaaS applications (Salesforce, Stripe, HubSpot, Google Analytics) expose data via REST APIs but don't push updates. Data teams must periodically pull data for analytics. Naive polling wastes API quotas and hits rate limits. Sophisticated patterns enable efficient, incremental extraction.

**Intent**: Periodically pull data from REST APIs with pagination, rate limiting, incremental extraction, and error handling.

**Incremental Strategies**:

*Timestamp-Based*: Query with `modified_since` or `created_after` filters.

```python
last_run = get_watermark()  # e.g., "2025-10-08T00:00:00Z"
response = requests.get(
    "https://api.stripe.com/v1/charges",
    params={"created[gte]": last_run},
    auth=(api_key, '')
)
```

*Cursor-Based*: Use API-provided cursors for pagination and resumption. Preferred over offset-based pagination.

```python
cursor = None
all_records = []

while True:
    params = {"limit": 100}
    if cursor:
        params["starting_after"] = cursor

    response = requests.get(url, params=params, auth=auth)
    data = response.json()

    all_records.extend(data["data"])

    if not data.get("has_more"):
        break
    cursor = data["data"][-1]["id"]
```

*Delta APIs*: Use vendor-specific delta/changes endpoints (Salesforce Bulk API, Google Drive Changes API).

**Rate Limiting**:

APIs enforce rate limits (requests/second, requests/day). Exceeding limits causes throttling (429 responses) or blocks.

```python
import time
from ratelimit import limits, sleep_and_retry

# Decorator-based rate limiting
@sleep_and_retry
@limits(calls=100, period=60)  # 100 calls per minute
def call_api(url, params):
    response = requests.get(url, params=params)

    # Respect Retry-After header
    if response.status_code == 429:
        retry_after = int(response.headers.get('Retry-After', 60))
        time.sleep(retry_after)
        return call_api(url, params)  # Retry

    response.raise_for_status()
    return response.json()
```

**Error Handling**:

Transient errors (timeouts, 5xx) warrant retries with exponential backoff. Client errors (4xx except 429) should not be retried—they indicate invalid requests.

```python
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

@retry(
    stop=stop_after_attempt(5),
    wait=wait_exponential(multiplier=1, min=2, max=60),
    retry=retry_if_exception_type((TimeoutError, requests.exceptions.ConnectionError))
)
def robust_api_call(url, params):
    response = requests.get(url, params=params, timeout=30)

    if response.status_code >= 500:
        raise requests.exceptions.HTTPError(f"Server error: {response.status_code}")

    response.raise_for_status()
    return response.json()
```

**Known Uses**:

- Marketing team ingesting campaign data from Google Ads, Facebook Ads, and LinkedIn APIs for multi-channel attribution: Hourly incremental pulls with cursor pagination reduced API costs by 70% vs. full extracts; detected schema change via validation before breaking dashboards.

- Finance team pulling Stripe transactions: Used Stripe's incremental events API with watermarking; achieved 15-minute freshness within rate limits; implemented exponential backoff to handle peak load throttling.

### 4.6 Change Data Capture (CDC) Patterns

CDC captures database changes in real-time without impacting source performance, enabling low-latency replication to data lakes and warehouses.

**Log-Based CDC**:

Most efficient approach. Reads database transaction logs (PostgreSQL WAL, MySQL binlog, Oracle redo logs) and emits change events.

**Architecture**:

```
Source DB → Transaction Log → Log Reader → Kafka → Data Lake
(Postgres)   (WAL)            (Debezium)    (CDC events) (Delta)
```

**Implementation with Debezium**:

```json
// Debezium PostgreSQL connector configuration
{
  "name": "postgres-cdc-connector",
  "config": {
    "connector.class": "io.debezium.connector.postgresql.PostgresConnector",
    "database.hostname": "postgres.example.com",
    "database.port": "5432",
    "database.user": "replicator",
    "database.password": "secret",
    "database.dbname": "production",
    "database.server.name": "prod-db",
    "table.include.list": "public.orders,public.customers",
    "plugin.name": "pgoutput",
    "publication.name": "debezium_pub",
    "slot.name": "debezium_slot",
    "transforms": "route",
    "transforms.route.type": "org.apache.kafka.connect.transforms.RegexRouter",
    "transforms.route.regex": "([^.]+)\\.([^.]+)\\.([^.]+)",
    "transforms.route.replacement": "$3"
  }
}
```

**Change Event Structure**:

```json
{
  "op": "u",  // operation: c=create, u=update, d=delete, r=read (snapshot)
  "before": {
    "order_id": 123,
    "status": "pending",
    "amount": 99.99
  },
  "after": {
    "order_id": 123,
    "status": "shipped",
    "amount": 99.99
  },
  "source": {
    "version": "1.9.5",
    "connector": "postgresql",
    "name": "prod-db",
    "ts_ms": 1696780800000,
    "snapshot": "false",
    "db": "production",
    "schema": "public",
    "table": "orders",
    "txId": 560987,
    "lsn": 23847623,
    "xmin": null
  },
  "ts_ms": 1696780801234
}
```

**Consumer Processing**:

```python
from kafka import KafkaConsumer
from delta.tables import DeltaTable
import json

def process_cdc_events():
    consumer = KafkaConsumer(
        'orders',
        bootstrap_servers=['kafka:9092'],
        value_deserializer=lambda m: json.loads(m.decode('utf-8')),
        auto_offset_reset='earliest',
        group_id='lakehouse-sync'
    )

    for message in consumer:
        event = message.value
        op = event['op']

        if op == 'd':
            # Delete
            order_id = event['before']['order_id']
            spark.sql(f"""
                DELETE FROM orders_bronze
                WHERE order_id = '{order_id}'
            """)
        else:
            # Insert or Update (upsert)
            record = event['after']
            df = spark.createDataFrame([record])

            delta_table = DeltaTable.forName(spark, "orders_bronze")
            delta_table.alias("target").merge(
                df.alias("source"),
                "target.order_id = source.order_id"
            ).whenMatchedUpdateAll() \
             .whenNotMatchedInsertAll() \
             .execute()
```

**Trigger-Based CDC**:

When log access is unavailable (managed databases, DBA restrictions), use triggers to capture changes to shadow tables.

```sql
-- Create change table
CREATE TABLE orders_changes (
    change_id BIGSERIAL PRIMARY KEY,
    operation_type VARCHAR(10),  -- INSERT, UPDATE, DELETE
    change_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    order_id INT,
    status VARCHAR(50),
    amount DECIMAL(10,2),
    -- Store before values for updates
    old_status VARCHAR(50),
    old_amount DECIMAL(10,2)
);

-- Create trigger function
CREATE OR REPLACE FUNCTION audit_orders() RETURNS TRIGGER AS $$
BEGIN
    IF (TG_OP = 'DELETE') THEN
        INSERT INTO orders_changes (operation_type, order_id, status, amount)
        VALUES ('DELETE', OLD.order_id, OLD.status, OLD.amount);
        RETURN OLD;
    ELSIF (TG_OP = 'UPDATE') THEN
        INSERT INTO orders_changes (operation_type, order_id, status, amount, old_status, old_amount)
        VALUES ('UPDATE', NEW.order_id, NEW.status, NEW.amount, OLD.status, OLD.amount);
        RETURN NEW;
    ELSIF (TG_OP = 'INSERT') THEN
        INSERT INTO orders_changes (operation_type, order_id, status, amount)
        VALUES ('INSERT', NEW.order_id, NEW.status, NEW.amount);
        RETURN NEW;
    END IF;
END;
$$ LANGUAGE plpgsql;

-- Attach trigger
CREATE TRIGGER orders_audit_trigger
AFTER INSERT OR UPDATE OR DELETE ON orders
FOR EACH ROW EXECUTE FUNCTION audit_orders();
```

**Outbox Pattern for CDC**:

For microservices that need both database writes and event publishing, the outbox pattern ensures atomic dual-write without distributed transactions.

```python
# Application writes to both business table and outbox table in single transaction
def create_order(order_data):
    with db.transaction():
        # Business write
        order_id = db.execute("""
            INSERT INTO orders (customer_id, amount, status)
            VALUES (%s, %s, %s)
            RETURNING order_id
        """, (order_data['customer_id'], order_data['amount'], 'pending'))

        # Outbox write (in same transaction)
        db.execute("""
            INSERT INTO outbox (aggregate_id, aggregate_type, event_type, payload)
            VALUES (%s, 'Order', 'OrderCreated', %s)
        """, (order_id, json.dumps(order_data)))

        db.commit()

# Separate CDC process reads outbox and publishes to Kafka
def outbox_publisher():
    last_id = get_checkpoint()

    while True:
        events = db.query("""
            SELECT id, aggregate_id, event_type, payload
            FROM outbox
            WHERE id > %s
            ORDER BY id
            LIMIT 100
        """, (last_id,))

        for event in events:
            kafka_producer.send(
                topic=event['event_type'],
                key=event['aggregate_id'],
                value=event['payload']
            )
            last_id = event['id']

        checkpoint(last_id)
        time.sleep(1)
```

**Known Uses**:

- Financial services replicating transactions from PostgreSQL to Snowflake: Debezium + Kafka achieved <5s latency with zero impact on production database.

- E-commerce syncing product catalog to Elasticsearch: MySQL binlog CDC reduced search index lag from 15 minutes to 10 seconds.

### 4.7 Advanced Ingestion Patterns

**Multi-Region Ingestion**:

For global operations, deploy regional ingestion tiers that collect data locally before centralizing, reducing cross-region transfer costs and improving latency.

```yaml
architecture:
  regions:
    - us-east-1:
        sources: [us-databases, us-apis]
        staging: s3://us-east-1-bronze/
        processing: local
        replication_to_central: hourly

    - eu-west-1:
        sources: [eu-databases, eu-apis]
        staging: s3://eu-west-1-bronze/
        processing: local
        replication_to_central: hourly
        compliance: GDPR (PII masked before replication)

  central:
    location: us-east-1
    consolidation: s3://central-bronze/
    processing: global analytics
```

**Edge Batching**:

For IoT devices or mobile apps, batch events at the edge before transmitting to reduce network costs and battery drain.

```python
# Mobile SDK batching configuration
class EventBatcher:
    def __init__(self, batch_size=100, flush_interval=300):
        self.batch = []
        self.batch_size = batch_size
        self.flush_interval = flush_interval  # 5 minutes
        self.last_flush = time.time()

    def add_event(self, event):
        self.batch.append(event)

        # Flush if size threshold or time threshold reached
        if len(self.batch) >= self.batch_size or \
           time.time() - self.last_flush > self.flush_interval:
            self.flush()

    def flush(self):
        if not self.batch:
            return

        # Compress and send batch
        compressed = gzip.compress(json.dumps(self.batch).encode())
        requests.post(
            'https://api.example.com/events/batch',
            data=compressed,
            headers={'Content-Encoding': 'gzip'}
        )

        self.batch = []
        self.last_flush = time.time()
```

**Backpressure Strategies**:

When consumers fall behind producers, implement backpressure to prevent resource exhaustion.

```python
# Spark Structured Streaming backpressure
spark.conf.set("spark.streaming.backpressure.enabled", "true")
spark.conf.set("spark.streaming.backpressure.initialRate", "1000")
spark.conf.set("spark.streaming.kafka.maxRatePerPartition", "500")

# Monitor consumer lag and pause consumption if threshold exceeded
def adaptive_backpressure():
    lag = get_consumer_lag()

    if lag > LAG_THRESHOLD_HIGH:
        # Pause consumption
        consumer.pause(*consumer.assignment())
        time.sleep(60)  # Let consumer catch up
    elif lag < LAG_THRESHOLD_LOW:
        # Resume consumption
        consumer.resume(*consumer.assignment())
```

### 4.8 Anti-Pattern: Dual Write Without Coordination

**Problem**: Writing to two systems (database + Kafka, database + cache) in separate transactions creates windows for partial failures, leading to inconsistency and data corruption.

```python
# ANTI-PATTERN: Dual write
def create_order(order):
    db.insert(order)           # Write to database
    kafka.send(order)          # Write to Kafka
    # If Kafka fails, downstream systems miss the order event!
```

**Failure Modes**:
- DB succeeds, Kafka fails → Event never published, downstream systems miss order
- DB fails, Kafka succeeds → Event published with no backing order record
- Both succeed but in different order on retry → Duplicate events

**Solution**: Use Outbox pattern or CDC to ensure atomic consistency. Write only to the database; let CDC publish events atomically.

```python
# CORRECT: Outbox pattern
def create_order(order):
    with db.transaction():
        db.insert_order(order)
        db.insert_outbox_event({
            'event_type': 'OrderCreated',
            'aggregate_id': order.id,
            'payload': order.to_json()
        })
        db.commit()  # Atomic: both or neither

# Separate CDC process publishes outbox to Kafka
```

---

## Chapter 5: Transformation Patterns

Transformation is where raw data becomes valuable analytical assets. This stage refines bronze data into clean silver tables and curated gold datasets, implementing business logic, joins, aggregations, and dimensional modeling. The patterns in this chapter enable scalable, maintainable transformations.

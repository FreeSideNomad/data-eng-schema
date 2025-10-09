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

### 5.1 Map and Filter: Foundation Transformations

**Intent**: Apply row-level transformations (map) and row-level filtering (filter) to clean, enrich, and reduce datasets before expensive operations like joins or aggregations.

**Problem**: Raw data contains noise, missing values, incorrect formats, and unnecessary records. Downstream processing becomes expensive when operating on unfiltered, uncleaned data. How do we efficiently clean and transform data at scale?

**Solution**: Apply stateless, parallelizable map and filter operations early in the pipeline to reduce data volume and improve quality before complex transformations.

**Map Operations** transform each row independently:

```python
from pyspark.sql import functions as F

# Bronze to Silver: Data cleansing and enrichment
bronze_events = spark.read.table("bronze.raw_events")

silver_events = bronze_events \
    .withColumn("event_timestamp", F.to_timestamp("event_time", "yyyy-MM-dd HH:mm:ss")) \
    .withColumn("user_id", F.regexp_extract("raw_user", r"user_(\d+)", 1).cast("int")) \
    .withColumn("amount_usd", F.col("amount") * F.col("exchange_rate")) \
    .withColumn("is_valid", F.when(
        (F.col("amount") > 0) & (F.col("user_id").isNotNull()),
        True
    ).otherwise(False)) \
    .withColumn("processed_at", F.current_timestamp())

# Write to Silver
silver_events.write.mode("append").saveAsTable("silver.events")
```

**Filter Operations** remove unwanted rows:

```python
# Filter invalid records early
valid_events = silver_events \
    .filter(F.col("is_valid") == True) \
    .filter(F.col("event_timestamp").isNotNull()) \
    .filter(F.col("amount_usd") > 0)

# Partition-level filtering (pushdown optimization)
recent_events = valid_events \
    .filter(F.col("date") >= "2025-01-01")  # Prune old partitions
```

**Consequences**:
- **Benefits**: Reduces data volume by 30-70% before expensive joins/aggregations; improves query performance; validates data quality early; parallelizes trivially across cluster
- **Drawbacks**: Stateless operations only; no cross-row logic; may require multiple passes for complex transformations

**Known Uses**:
- E-commerce pipeline filtering bot traffic and invalid transactions: Reduced downstream processing cost by 60% by removing 40% of raw events.
- IoT sensor data cleaning: Map operations normalized sensor readings and filtered out-of-range values, reducing storage by 50%.

---

### 5.2 Join Patterns: Combining Datasets at Scale

**Intent**: Efficiently combine large datasets using different join strategies optimized for data size, cardinality, and cluster resources.

#### 5.2.1 Broadcast Join

**Problem**: Joining a large table (billions of rows) with a small dimension table (thousands to millions of rows) requires shuffling massive amounts of data across the network, which is slow and expensive.

**Solution**: Broadcast the smaller table to all executor nodes, eliminating shuffle for the large table. Each partition of the large table joins locally with the in-memory copy of the small table.

```python
from pyspark.sql import functions as F

# Large fact table: 10 billion transactions
transactions = spark.read.table("silver.transactions")  # 500 GB

# Small dimension table: 10,000 products
products = spark.read.table("gold.products")  # 5 MB

# Broadcast join (Spark auto-detects if small table < 10 MB)
enriched_transactions = transactions.join(
    F.broadcast(products),
    transactions.product_id == products.product_id,
    "left"
).select(
    transactions["*"],
    products["product_name"],
    products["category"],
    products["brand"]
)
```

**When to Use**:
- Small table < 100 MB (ideally < 10 MB)
- Large table too big to shuffle (> 100 GB)
- High join selectivity (most rows match)

**Consequences**:
- **Benefits**: No shuffle for large table; 10-100x faster than shuffle join; predictable performance
- **Drawbacks**: Requires small table fit in executor memory; broadcasts to all nodes (network cost for small table); OOM errors if small table misjudged

**Known Uses**: Enriching clickstream events (10B rows) with user profiles (1M rows) reduced join time from 45 minutes to 3 minutes.

#### 5.2.2 Bucketed Join

**Problem**: Joining two large tables (both billions of rows) with shuffle join requires expensive full data redistribution across the network, often causing spills to disk and long execution times.

**Solution**: Pre-bucket both tables on the join key with the same number of buckets and bucketing algorithm. Spark co-locates matching buckets on the same executors, eliminating shuffle at query time.

```python
# Create bucketed tables (one-time setup)
transactions.write \
    .bucketBy(200, "user_id") \
    .sortBy("transaction_date") \
    .mode("overwrite") \
    .saveAsTable("silver.transactions_bucketed")

user_profiles.write \
    .bucketBy(200, "user_id") \
    .sortBy("user_id") \
    .mode("overwrite") \
    .saveAsTable("silver.user_profiles_bucketed")

# Query with bucket join (NO SHUFFLE!)
result = spark.read.table("silver.transactions_bucketed") \
    .join(
        spark.read.table("silver.user_profiles_bucketed"),
        "user_id",
        "inner"
    )

# Spark recognizes co-located buckets and skips shuffle
```

**When to Use**:
- Both tables are large (> 10 GB each)
- Join performed repeatedly (benefit amortizes bucketing cost)
- Stable join key (user_id, product_id, etc.)
- Cluster has sufficient memory to avoid shuffle spills

**Consequences**:
- **Benefits**: Eliminates shuffle for repeated joins; 3-10x faster than shuffle join; reduces network traffic; predictable performance
- **Drawbacks**: Upfront cost to bucket tables; requires re-bucketing if join key changes; storage overhead (sorted buckets); number of buckets must match

**Known Uses**: Data warehouse joining daily sales (5B rows) with customer dimensions (500M rows) daily: Bucketing reduced join time from 2 hours to 20 minutes.

#### 5.2.3 Temporal Joins (Point-in-Time Correct Joins)

**Problem**: Joining event data with slowly changing dimensions (SCDs) requires matching each event to the dimension value that was valid at the event's timestamp, not the current value. Naive joins produce incorrect historical analysis.

**Solution**: Implement range-based joins that match events to dimension records valid during the event's time window.

```python
from pyspark.sql import functions as F

# Events with timestamps
events = spark.read.table("silver.transactions") \
    .select("transaction_id", "user_id", "transaction_timestamp", "amount")

# SCD Type 2: User profiles with validity periods
user_profiles = spark.read.table("gold.user_profiles_scd2") \
    .select("user_id", "segment", "valid_from", "valid_to")

# Point-in-time correct join
pit_correct = events.join(
    user_profiles,
    (events.user_id == user_profiles.user_id) &
    (events.transaction_timestamp >= user_profiles.valid_from) &
    (events.transaction_timestamp < F.coalesce(user_profiles.valid_to, F.lit("2999-12-31"))),
    "left"
).select(
    events["*"],
    user_profiles["segment"].alias("user_segment_at_transaction_time")
)
```

**Optimized Implementation with Window Functions**:

```python
from pyspark.sql.window import Window

# Alternative: ASOF join using window functions
windowed_profiles = user_profiles.withColumn(
    "rank",
    F.row_number().over(
        Window.partitionBy("user_id")
        .orderBy(F.desc("valid_from"))
    )
).filter(F.col("rank") == 1)  # Current profile

asof_join = events.join(
    windowed_profiles,
    events.user_id == windowed_profiles.user_id,
    "left"
)
```

**Consequences**:
- **Benefits**: Historically accurate analytics; supports SCD Type 2 analysis; enables audit and compliance reporting
- **Drawbacks**: Range joins are expensive (no hash-based optimization); requires SCD maintenance; complex query logic; performance degrades with many SCD versions

**Known Uses**: Financial regulatory reporting requiring point-in-time customer risk segments: Temporal joins ensured accurate historical compliance reporting for 5-year audit window.

---

### 5.3 Windowed Aggregation

**Intent**: Compute aggregations over time-based or session-based windows in streaming or batch workloads, enabling real-time analytics and event-driven metrics.

**Problem**: Streaming data arrives continuously, but business metrics require aggregations over fixed time intervals (hourly revenue, 5-minute page views) or sessions (user session duration). How do we compute these aggregations efficiently on unbounded streams?

**Solution**: Apply tumbling, sliding, or session windows to group events into finite windows, then compute aggregations within each window.

**Tumbling Windows** (non-overlapping, fixed-size):

```python
from pyspark.sql import functions as F
from pyspark.sql.functions import window

events = spark.readStream \
    .format("kafka") \
    .option("kafka.bootstrap.servers", "kafka:9092") \
    .option("subscribe", "clickstream") \
    .load() \
    .selectExpr("CAST(value AS STRING) as json") \
    .select(F.from_json(F.col("json"), schema).alias("data")) \
    .select("data.*")

# 5-minute tumbling windows
tumbling_agg = events \
    .withWatermark("event_timestamp", "10 minutes") \
    .groupBy(
        window(F.col("event_timestamp"), "5 minutes"),
        F.col("page_url")
    ) \
    .agg(
        F.count("*").alias("page_views"),
        F.countDistinct("user_id").alias("unique_visitors")
    ) \
    .select(
        F.col("window.start").alias("window_start"),
        F.col("window.end").alias("window_end"),
        "page_url",
        "page_views",
        "unique_visitors"
    )

tumbling_agg.writeStream \
    .format("delta") \
    .option("checkpointLocation", "s3://checkpoints/page_views/") \
    .outputMode("append") \
    .toTable("gold.page_views_5min")
```

**Sliding Windows** (overlapping windows):

```python
# 10-minute windows sliding every 5 minutes (overlaps)
sliding_agg = events \
    .withWatermark("event_timestamp", "15 minutes") \
    .groupBy(
        window(F.col("event_timestamp"), "10 minutes", "5 minutes"),
        F.col("product_id")
    ) \
    .agg(
        F.sum("amount").alias("revenue"),
        F.count("*").alias("purchase_count")
    )
```

**Session Windows** (gap-based):

```python
# Session: Events grouped until 30-minute inactivity gap
from pyspark.sql.functions import session_window

session_agg = events \
    .withWatermark("event_timestamp", "1 hour") \
    .groupBy(
        session_window(F.col("event_timestamp"), "30 minutes"),
        F.col("user_id")
    ) \
    .agg(
        F.count("*").alias("events_in_session"),
        F.sum("duration_seconds").alias("total_session_duration")
    )
```

**Consequences**:
- **Benefits**: Real-time metrics on streaming data; handles late-arriving events with watermarks; aggregates unbounded streams into bounded windows; efficient incremental updates
- **Drawbacks**: Watermark tuning required to balance latency vs. completeness; sliding windows duplicate events (storage/compute overhead); session windows variable-size (harder to optimize)

**Known Uses**:
- Real-time dashboard aggregating IoT sensor readings into 1-minute windows: Processed 5M events/sec with <10s latency.
- User session analytics with 30-minute gap windows: Identified user engagement patterns across 100M daily sessions.

---

### 5.4 Slowly Changing Dimensions (SCDs)

**Intent**: Track historical changes to dimension attributes over time, supporting point-in-time analysis, trend tracking, and compliance reporting.

**Problem**: Dimension data changes over time (customer addresses, product prices, employee departments), but we need to query historical state and analyze trends. How do we preserve history without overwriting current values?

#### 5.4.1 SCD Type 1: Overwrite (No History)

**Strategy**: Overwrite old values with new values. No history preserved.

```python
# Incoming customer updates
new_customers = spark.read.format("delta").load("s3://bronze/customer_updates/")

# Merge: Update existing, insert new
from delta.tables import DeltaTable

target = DeltaTable.forPath(spark, "s3://gold/dim_customers/")

target.alias("target").merge(
    new_customers.alias("source"),
    "target.customer_id = source.customer_id"
).whenMatchedUpdate(set={
    "email": "source.email",
    "address": "source.address",
    "phone": "source.phone",
    "updated_at": "source.updated_at"
}).whenNotMatchedInsertAll().execute()
```

**Use When**: History not needed (email corrections, typo fixes); simplest implementation; current state sufficient for analysis.

**Consequences**: Lost historical context; cannot reconstruct past states; smallest storage footprint.

#### 5.4.2 SCD Type 2: Add New Row (Full History)

**Strategy**: Insert a new row for each change, with validity timestamps to track when each version was active. Most common pattern for analytical warehouses.

```python
from pyspark.sql import functions as F

# Incoming customer changes
new_customers = spark.read.table("bronze.customer_updates")

# Existing SCD Type 2 table
existing_customers = spark.read.table("gold.dim_customers_scd2")

# Find changed records
changes = new_customers.alias("new").join(
    existing_customers.alias("old").filter(F.col("is_current") == True),
    "customer_id",
    "inner"
).filter(
    (F.col("new.segment") != F.col("old.segment")) |
    (F.col("new.tier") != F.col("old.tier"))
).select("new.*")

# Close out old records
updates = changes.select(
    F.col("customer_id"),
    F.lit(False).alias("is_current"),
    F.current_timestamp().alias("valid_to")
)

target = DeltaTable.forPath(spark, "s3://gold/dim_customers_scd2/")

# Update old records to close them
target.alias("target").merge(
    updates.alias("updates"),
    "target.customer_id = updates.customer_id AND target.is_current = true"
).whenMatchedUpdate(set={
    "is_current": "updates.is_current",
    "valid_to": "updates.valid_to"
}).execute()

# Insert new records
new_records = changes.select(
    F.col("customer_id"),
    F.col("segment"),
    F.col("tier"),
    F.current_timestamp().alias("valid_from"),
    F.lit(None).cast("timestamp").alias("valid_to"),
    F.lit(True).alias("is_current")
)

new_records.write.format("delta").mode("append").save("s3://gold/dim_customers_scd2/")
```

**Use When**: Full history required for compliance, trend analysis, or point-in-time reporting; changes infrequent relative to dimension size.

**Consequences**: Complete history preserved; supports temporal joins; storage grows with change frequency; queries must filter `is_current = true` for latest.

#### 5.4.3 SCD Type 6: Hybrid (Current + Historical)

**Strategy**: Combine Type 1 (current value columns) + Type 2 (historical rows) for fast current-state queries while preserving history.

```python
# Schema combines current and historical attributes
scd6_schema = StructType([
    StructField("customer_id", IntegerType()),
    StructField("segment_current", StringType()),      # Type 1: Current value
    StructField("segment_historical", StringType()),   # Type 2: Historical value
    StructField("tier_current", StringType()),
    StructField("tier_historical", StringType()),
    StructField("valid_from", TimestampType()),
    StructField("valid_to", TimestampType()),
    StructField("is_current", BooleanType())
])

# On update: Insert new row with historical values + update all rows with new current values
target.alias("target").merge(
    changes.alias("source"),
    "target.customer_id = source.customer_id"
).whenMatchedUpdate(set={
    "segment_current": "source.segment",  # Update current value on ALL rows
    "tier_current": "source.tier"
}).execute()

# Insert new historical row
new_historical = changes.select(
    "customer_id",
    F.col("segment").alias("segment_current"),
    F.col("segment").alias("segment_historical"),
    F.col("tier").alias("tier_current"),
    F.col("tier").alias("tier_historical"),
    F.current_timestamp().alias("valid_from"),
    F.lit(None).cast("timestamp").alias("valid_to"),
    F.lit(True).alias("is_current")
)

new_historical.write.format("delta").mode("append").save("s3://gold/dim_customers_scd6/")
```

**Use When**: Frequent queries need current values; occasional queries need historical analysis; balance performance and completeness.

**Consequences**: Fast current-state queries (no `is_current` filter needed); full history available; higher storage cost; update complexity.

---

### 5.5 Merge/Upsert Operations

**Intent**: Incrementally update target tables by merging source data, inserting new records, updating changed records, and optionally deleting obsolete records.

**Problem**: Batch rewriting entire tables is inefficient for incremental updates. How do we apply only changed data while maintaining transactional consistency?

**Solution**: Use Delta Lake/Iceberg/Hudi MERGE operations to atomically apply inserts, updates, and deletes in a single transaction.

```python
from delta.tables import DeltaTable
from pyspark.sql import functions as F

# Source: Daily customer updates from CRM
source_updates = spark.read.table("bronze.crm_customer_updates") \
    .filter(F.col("update_date") == F.current_date())

# Target: Gold customer dimension
target = DeltaTable.forPath(spark, "s3://gold/dim_customers/")

# Merge: Update matched, insert unmatched, optionally delete
target.alias("target").merge(
    source_updates.alias("source"),
    "target.customer_id = source.customer_id"
).whenMatchedUpdate(
    condition="source.is_deleted = false",
    set={
        "customer_name": "source.customer_name",
        "email": "source.email",
        "segment": "source.segment",
        "updated_at": "source.updated_at"
    }
).whenMatchedDelete(
    condition="source.is_deleted = true"
).whenNotMatchedInsert(
    condition="source.is_deleted = false",
    values={
        "customer_id": "source.customer_id",
        "customer_name": "source.customer_name",
        "email": "source.email",
        "segment": "source.segment",
        "created_at": "source.created_at",
        "updated_at": "source.updated_at"
    }
).execute()
```

**Idempotent Upserts with Deduplication**:

```python
# Deduplicate source before merge
deduplicated_source = source_updates \
    .withColumn("row_num", F.row_number().over(
        Window.partitionBy("customer_id").orderBy(F.desc("updated_at"))
    )) \
    .filter(F.col("row_num") == 1) \
    .drop("row_num")

# Merge deduplicated source
target.alias("target").merge(
    deduplicated_source.alias("source"),
    "target.customer_id = source.customer_id"
).whenMatchedUpdate(
    condition="source.updated_at > target.updated_at",  # Only if newer
    set={"email": "source.email", "updated_at": "source.updated_at"}
).whenNotMatchedInsertAll().execute()
```

**Consequences**:
- **Benefits**: Efficient incremental updates (only changed data); ACID transactions; supports deletes; idempotent (safe to retry)
- **Drawbacks**: Requires lakehouse format (Delta, Iceberg, Hudi); merge performance degrades with large updates; requires merge key (no upsert on unkeyed data)

**Known Uses**: E-commerce product catalog upserts: Merging 100K daily product updates into 10M catalog took 3 minutes vs. 45 minutes full rewrite.

---

### 5.6 Change Data Joins

**Intent**: Join streaming CDC events with current dimension snapshots or historical states, enriching change events with contextual attributes.

**Problem**: CDC events contain only changed columns (before/after), but downstream analytics needs full context from related dimensions. How do we enrich CDC streams efficiently?

**Solution**: Join CDC events with materialized dimension tables, handling insert/update/delete events differently.

```python
# CDC stream from Debezium
cdc_stream = spark.readStream \
    .format("kafka") \
    .option("kafka.bootstrap.servers", "kafka:9092") \
    .option("subscribe", "postgres.public.orders") \
    .load() \
    .selectExpr("CAST(value AS STRING) as json") \
    .select(F.from_json(F.col("json"), cdc_schema).alias("data")) \
    .select("data.*")

# Dimensions: Customers (batch)
customers = spark.read.table("gold.dim_customers")

# Enrich CDC events
enriched_cdc = cdc_stream.join(
    F.broadcast(customers),
    cdc_stream.after.customer_id == customers.customer_id,
    "left"
).select(
    F.col("after.*"),  # Changed order data
    F.col("op").alias("cdc_operation"),  # c=create, u=update, d=delete
    customers.customer_name,
    customers.customer_segment,
    customers.customer_tier
)

# Write enriched CDC to Gold
enriched_cdc.writeStream \
    .format("delta") \
    .option("checkpointLocation", "s3://checkpoints/enriched_orders/") \
    .outputMode("append") \
    .toTable("gold.orders_enriched")
```

**Handling Deletes**:

```python
# For delete events, join on "before" state
enriched_with_deletes = cdc_stream.join(
    F.broadcast(customers),
    F.when(F.col("op") == "d", F.col("before.customer_id"))
     .otherwise(F.col("after.customer_id")) == customers.customer_id,
    "left"
)
```

**Consequences**:
- **Benefits**: Enriched CDC events enable dimensional analysis; decouples CDC from dimension lookup overhead; supports real-time analytics
- **Drawbacks**: Dimension staleness (batch refresh lag); delete events need special handling; broadcast join limited to small dimensions

---

### 5.7 GDPR Erasure and Debug Sampling

#### 5.7.1 GDPR Right-to-Erasure

**Intent**: Permanently remove or anonymize personal data in compliance with GDPR/CCPA right-to-be-forgotten requests, while maintaining data integrity and auditability.

**Problem**: Lakehouse data is immutable (append-only). How do we delete specific user data across billions of rows in Parquet files without rewriting entire tables?

**Solution**: Use Delta Lake MERGE with DELETE or UPDATE to tombstone/anonymize records, leveraging file-level pruning and data skipping.

```python
from delta.tables import DeltaTable

# GDPR erasure request
user_to_erase = "user_12345"

# Delete from transactional tables
transactions = DeltaTable.forPath(spark, "s3://gold/transactions/")
transactions.delete(f"user_id = '{user_to_erase}'")

# Anonymize in dimensional tables
customers = DeltaTable.forPath(spark, "s3://gold/dim_customers/")
customers.update(
    condition=f"customer_id = '{user_to_erase}'",
    set={
        "email": "'redacted@example.com'",
        "name": "'[REDACTED]'",
        "phone": "NULL",
        "address": "NULL",
        "gdpr_erased_at": "current_timestamp()"
    }
)

# Vacuum to physically delete files (after retention period)
spark.sql(f"""
    VACUUM gold.transactions RETAIN 0 HOURS
""")
```

**Audit Trail**:

```python
# Log erasure event
erasure_log = spark.createDataFrame([{
    "user_id": user_to_erase,
    "erased_at": datetime.utcnow(),
    "tables_affected": ["transactions", "dim_customers", "events"],
    "records_deleted": 15234,
    "request_id": "gdpr-2025-10-09-001"
}])

erasure_log.write.format("delta").mode("append").save("s3://audit/gdpr_erasures/")
```

**Consequences**:
- **Benefits**: GDPR/CCPA compliant; Delta Lake optimizes deletes (file pruning); vacuum reclaims storage
- **Drawbacks**: Vacuum requires retention period (default 7 days); large-scale deletions trigger file rewrites; downstream cached views may retain stale data

#### 5.7.2 Debug Sampling

**Intent**: Sample production data for development/debugging environments with reduced volume, preserved data distributions, and privacy protection.

**Problem**: Testing transformations on full production data is slow and expensive. Random sampling may miss edge cases. How do we create representative, privacy-safe debug datasets?

**Solution**: Apply stratified sampling to preserve data distributions while reducing volume by 100-1000x.

```python
# Stratified sampling: Preserve distribution across key dimensions
debug_sample = spark.read.table("gold.transactions") \
    .filter(F.col("date") >= "2025-09-01") \
    .sampleBy("country", fractions={
        "US": 0.01,      # 1% of US transactions
        "UK": 0.05,      # 5% of UK transactions (smaller volume)
        "DE": 0.05,
        "FR": 0.05
    }, seed=42)

# Anonymize PII
debug_anonymized = debug_sample \
    .withColumn("user_id", F.expr("md5(user_id)")) \
    .withColumn("email", F.lit("debug@example.com")) \
    .drop("credit_card", "ssn")

# Write to dev environment
debug_anonymized.write.mode("overwrite").saveAsTable("dev.transactions_sample")
```

**Deterministic Sampling for Reproducibility**:

```python
# Use hash-based sampling for reproducibility
reproducible_sample = spark.read.table("gold.transactions") \
    .filter("abs(hash(transaction_id)) % 100 < 1")  # Exactly 1%
```

**Consequences**:
- **Benefits**: Fast development iterations; reduced compute costs; privacy-safe (PII removed); reproducible with seed
- **Drawbacks**: May miss rare edge cases; sampling bias if stratification wrong; anonymization may break referential integrity

---

### 5.8 Summary: Transformation Best Practices

1. **Apply map/filter early** to reduce data volume before expensive operations
2. **Choose join strategy based on table sizes**: Broadcast (<100 MB), bucketed (both large), shuffle (fallback)
3. **Use temporal joins for SCD analysis** to ensure point-in-time correctness
4. **Window aggregations require watermarks** to handle late data and bound state
5. **Select SCD type based on history needs**: Type 1 (no history), Type 2 (full history), Type 6 (hybrid)
6. **Merge/upsert incrementally** instead of full rewrites for efficiency
7. **Enrich CDC streams with dimension joins** for contextual analytics
8. **GDPR erasure requires vacuum** to physically delete data
9. **Stratified sampling preserves distributions** for representative debug datasets

These transformation patterns form the core of the Silver→Gold refinement process, turning cleaned data into curated, analytics-ready datasets.

---

## Chapter 6: Storage Patterns

Storage optimization ensures query performance, cost efficiency, and operational excellence in lakehouse architectures. Modern table formats (Delta Lake, Apache Iceberg, Apache Hudi) provide ACID transactions, time travel, and schema evolution, but require active maintenance to sustain performance. This chapter covers essential storage patterns that maintain table health at scale.

### 6.1 Lakehouse Format Maintenance

**Intent**: Maintain optimal performance and storage efficiency through periodic OPTIMIZE, VACUUM, and compaction operations on lakehouse tables.

**Problem**: Delta Lake, Iceberg, and Hudi tables accumulate small files from streaming writes and transaction logs from updates. Without maintenance, query performance degrades (10-100x slower), storage costs explode, and metadata overhead increases dramatically. How do we automate maintenance operations to sustain production-grade performance?

**Solution**: Implement scheduled maintenance jobs that consolidate small files (OPTIMIZE/compaction), remove obsolete data file versions (VACUUM), and clean up metadata.

**Delta Lake Maintenance**:

```python
from pyspark.sql import SparkSession
from delta.tables import DeltaTable

spark = SparkSession.builder \
    .appName("delta-maintenance") \
    .config("spark.databricks.delta.optimizeWrite.enabled", "true") \
    .config("spark.databricks.delta.autoCompact.enabled", "true") \
    .getOrCreate()

# OPTIMIZE: Consolidate small files
spark.sql("""
    OPTIMIZE events
    WHERE dt >= current_date() - interval 7 days
""").show()

# VACUUM: Remove old data file versions
delta_table = DeltaTable.forPath(spark, "s3://lakehouse/silver/events")
delta_table.vacuum(168)  # 7 days retention

# Check table health
detail = spark.sql("DESCRIBE DETAIL events").collect()[0]
print(f"Files: {detail['numFiles']}, Avg size: {detail['sizeInBytes'] / detail['numFiles'] / (1024**2):.2f} MB")
```

**Iceberg Maintenance**:

```python
# Expire old snapshots
spark.sql("""
    CALL glue_catalog.system.expire_snapshots(
        table => 'production.events',
        older_than => TIMESTAMP '2025-09-01',
        retain_last => 100
    )
""")

# Rewrite small files
spark.sql("""
    CALL glue_catalog.system.rewrite_data_files(
        table => 'production.events',
        strategy => 'binpack',
        where => 'event_date >= current_date() - interval 30 days',
        options => map('target-file-size-bytes', '536870912')
    )
""")
```

**Hudi Compaction**:

```python
# Hudi clustering with sort columns
hudi_options = {
    'hoodie.clustering.async.enabled': 'true',
    'hoodie.clustering.plan.strategy.sort.columns': 'user_id,timestamp',
    'hoodie.clustering.plan.strategy.target.file.max.bytes': '1073741824',
}

df.write.format("hudi") \
    .options(**hudi_options) \
    .mode("append") \
    .save("s3://lakehouse/hudi/user_activity/")
```

**Consequences**:
- **Benefits**: 10-100x query speedup; 30-50% storage reduction; fewer files reduce metadata overhead and S3 listing costs; concurrent-safe ACID operations
- **Drawbacks**: Compute cost for rewriting data; temporary storage spike (2x) during optimization; aggressive vacuum limits time-travel window

**Known Uses**: Real-time analytics platform (1M events/sec) running OPTIMIZE every 4 hours achieved 50x query speedup and 40% storage reduction.

---

### 6.2 Z-Order and Data Clustering

**Intent**: Optimize data layout through multi-dimensional clustering (Z-ordering, Hilbert curves, sort-based clustering) to dramatically improve query performance by colocating related data.

**Problem**: Queries often filter on multiple columns simultaneously (e.g., `WHERE user_id = X AND event_type = Y`). Traditional row-based or column-based layouts don't optimize for multi-dimensional access. How do we organize data layout to enable efficient data skipping for multi-dimensional queries?

**Solution**: Apply Z-ordering (space-filling curves) or sort-based clustering to organize data so that records likely to be queried together are physically colocated, enabling efficient file-level pruning.

**Delta Lake Z-ORDER**:

```python
# Z-ORDER on high-cardinality columns
spark.sql("""
    OPTIMIZE events
    WHERE dt >= current_date() - interval 7 days
    ZORDER BY (user_id, event_type, session_id)
""")

# Verify data skipping effectiveness
spark.conf.set("spark.databricks.delta.stats.collect", "true")

# Query with explain to see file pruning
spark.sql("""
    EXPLAIN COST
    SELECT COUNT(*)
    FROM events
    WHERE user_id = 'user_12345'
      AND event_type = 'page_view'
      AND dt >= '2025-10-01'
""").show(truncate=False)
```

**When to Use Z-ORDER**:
- High-cardinality columns (millions of distinct values like `user_id`, `customer_id`)
- Queries filter on 2-4 columns simultaneously
- Column appears frequently in WHERE clauses (high selectivity)

**Column Selection Best Practices**:

```yaml
z_order_columns:
  ideal_candidates:
    - user_id: cardinality=10M, selectivity=high
    - event_type: cardinality=500, selectivity=high
    - session_id: cardinality=50M, selectivity=medium

  avoid:
    - timestamp: low cardinality in Z-ORDER (use partitioning instead)
    - boolean_flags: only 2 values, no benefit
    - low_selectivity_columns: rarely in WHERE clauses
```

**Iceberg Sort Order**:

```python
# Create table with sort order
spark.sql("""
    CREATE TABLE glue_catalog.production.orders (
        order_id STRING,
        customer_id STRING,
        order_date DATE,
        total_amount DECIMAL(10,2)
    )
    USING iceberg
    PARTITIONED BY (days(order_date))
""")

# Set sort order (applies to future writes)
spark.sql("""
    ALTER TABLE glue_catalog.production.orders
    WRITE ORDERED BY customer_id, order_date DESC
""")

# Rewrite existing data with sorting
spark.sql("""
    CALL glue_catalog.system.rewrite_data_files(
        table => 'production.orders',
        strategy => 'sort',
        sort_order => 'customer_id ASC, order_date DESC',
        where => 'order_date >= current_date() - interval 30 days'
    )
""")
```

**Consequences**:
- **Benefits**: 10-100x faster multi-dimensional queries; 80-95% reduction in data scanned; no separate index overhead; works at petabyte scale
- **Drawbacks**: Write amplification (data rewritten); limited to 2-4 columns (diminishing returns); clustering degrades as new unordered data arrives; wrong column selection provides little benefit

**Known Uses**: Advertising analytics (100B impressions) with Z-ORDER on (user_id, campaign_id, timestamp) achieved 95% data scan reduction and query time improvement from 5 minutes to 15 seconds.

---

### 6.3 Automated Vacuum and Optimize Policies

**Intent**: Establish policy-driven, automated maintenance schedules for hundreds to thousands of lakehouse tables based on workload patterns.

**Problem**: Manual maintenance doesn't scale. Tables have diverse requirements (streaming vs. batch, hot vs. archive, high vs. low query frequency). How do we automatically maintain optimal performance across a diverse table portfolio without manual intervention?

**Solution**: Implement a policy engine that classifies tables by workload characteristics and automatically schedules appropriate maintenance operations.

**Policy Framework**:

```yaml
table_policies:
  streaming_hot:
    classification:
      write_pattern: streaming
      update_frequency: high
      query_frequency: high

    maintenance:
      optimize:
        schedule: "0 */6 * * *"  # Every 6 hours
        strategy: incremental
        target_partitions: "dt >= current_date() - interval 3 days"
        z_order_enabled: true
        z_order_columns: [user_id, event_type]

      vacuum:
        schedule: "0 3 * * SUN"  # Weekly
        retention_hours: 168

  batch_regular:
    classification:
      write_pattern: batch
      update_frequency: daily

    maintenance:
      optimize:
        schedule: "0 2 * * *"  # Daily at 2 AM
        trigger_after_writes: true

      vacuum:
        schedule: "0 4 * * *"
        retention_hours: 720  # 30 days

  historical_archive:
    classification:
      write_pattern: append_only
      query_frequency: low

    maintenance:
      optimize:
        schedule: "0 2 1 * *"  # Monthly
        strategy: full_table

      vacuum:
        schedule: "0 3 1 */3 *"  # Quarterly
        retention_hours: 2160  # 90 days
```

**Policy Engine Implementation**:

```python
from dataclasses import dataclass
from typing import Dict

@dataclass
class TableMetadata:
    name: str
    avg_writes_per_hour: float
    avg_queries_per_day: float
    avg_file_size_mb: float
    days_since_last_write: int

class PolicyEngine:
    def classify_table(self, table: TableMetadata) -> str:
        """Auto-classify table based on characteristics"""

        # Streaming hot pattern
        if table.avg_writes_per_hour > 10 and table.avg_file_size_mb < 64:
            return 'streaming_hot'

        # Batch regular pattern
        if table.avg_writes_per_hour >= 1:
            return 'batch_regular'

        # Archive pattern
        if table.days_since_last_write > 30 and table.avg_queries_per_day < 1:
            return 'historical_archive'

        return 'batch_regular'  # Default

# Usage
table = TableMetadata(
    name='events.clickstream',
    avg_writes_per_hour=120,
    avg_queries_per_day=500,
    avg_file_size_mb=32,
    days_since_last_write=0
)

policy = engine.classify_table(table)  # Returns 'streaming_hot'
```

**Intelligent Scheduling**:

```yaml
scheduling:
  resource_management:
    max_concurrent_optimizations: 3
    max_concurrent_vacuums: 2

  conflict_avoidance:
    avoid_peak_hours: [8-18]  # 8 AM - 6 PM
    check_cluster_load:
      max_cpu_percent: 70
      max_memory_percent: 80

  priority_queue:
    - priority: critical
      tables_pattern: "gold.*"
    - priority: medium
      tables_pattern: "silver.*"
    - priority: low
      tables_pattern: "bronze.*"
```

**Consequences**:
- **Benefits**: Automated operations at scale (1000+ tables); consistent performance; cost efficiency (optimized compute spend); compliance (automated retention)
- **Drawbacks**: Initial setup complexity; over-automation risk (wasted resources); policy drift as table characteristics change

**Known Uses**: E-commerce platform (200+ tables) with 4 policy tiers achieved 90% reduction in manual maintenance effort and 35% storage cost reduction.

---

### 6.4 Time Travel and Versioning

**Intent**: Query historical versions of data, enable point-in-time analysis, audit trails, rollback capabilities, and reproducible analytics through table format versioning.

**Problem**: Compliance requires audit trails (SOX, GDPR). Data quality issues need historical investigation. Machine learning requires reproducible training data. Accidental corruption needs recovery. How do we enable these capabilities without explicit backups?

**Solution**: Leverage Delta Lake/Iceberg/Hudi versioning to maintain snapshot history, expose time-travel interfaces, and provide rollback mechanisms.

**Delta Lake Time Travel**:

```python
# Query as of version
df_version = spark.read.format("delta") \
    .option("versionAsOf", 10) \
    .load("s3://lakehouse/gold/transactions")

# Query as of timestamp
df_timestamp = spark.read.format("delta") \
    .option("timestampAsOf", "2025-10-01 00:00:00") \
    .load("s3://lakehouse/gold/transactions")

# SQL syntax
spark.sql("""
    SELECT COUNT(*), SUM(amount)
    FROM delta.`s3://lakehouse/gold/transactions`
    VERSION AS OF 10
""")

spark.sql("""
    SELECT COUNT(*), SUM(amount)
    FROM delta.`s3://lakehouse/gold/transactions`
    TIMESTAMP AS OF '2025-10-01'
""")

# View table history
history = spark.sql("""
    DESCRIBE HISTORY delta.`s3://lakehouse/gold/transactions`
""")
history.select("version", "timestamp", "operation", "operationMetrics").show(20, truncate=False)

# Rollback to previous version
spark.sql("""
    RESTORE TABLE delta.`s3://lakehouse/gold/transactions`
    TO VERSION AS OF 10
""")
```

**Change Data Feed (Incremental Queries)**:

```python
# Enable Change Data Feed
spark.sql("""
    ALTER TABLE delta.`s3://lakehouse/gold/transactions`
    SET TBLPROPERTIES (delta.enableChangeDataFeed = true)
""")

# Read changes between versions
changes = spark.read.format("delta") \
    .option("readChangeData", True) \
    .option("startingVersion", 5) \
    .option("endingVersion", 10) \
    .load("s3://lakehouse/gold/transactions")

changes.groupBy("_change_type").count().show()
# _change_type: insert, update_preimage, update_postimage, delete
```

**Iceberg Time Travel**:

```python
# Query specific snapshot
df_snapshot = spark.read \
    .option("snapshot-id", 1234567890) \
    .table("glue_catalog.production.events")

# Query as of timestamp
df_timestamp = spark.read \
    .option("as-of-timestamp", "2025-10-01 00:00:00") \
    .table("glue_catalog.production.events")

# SQL syntax
spark.sql("""
    SELECT COUNT(*)
    FROM glue_catalog.production.events
    FOR SYSTEM_VERSION AS OF 1234567890
""")

# View snapshot history
spark.sql("""
    SELECT snapshot_id, committed_at, summary
    FROM glue_catalog.production.events.snapshots
    ORDER BY committed_at DESC
""").show(20, truncate=False)

# Create named snapshot (tag) for ML reproducibility
spark.sql("""
    ALTER TABLE glue_catalog.production.events
    CREATE TAG `model_v1_training` AS OF VERSION 1234567890
    RETAIN 365 DAYS
""")

# Query using tag
df_tag = spark.read \
    .option("snapshot-id", "model_v1_training") \
    .table("glue_catalog.production.events")

# Rollback to snapshot
spark.sql("""
    CALL glue_catalog.system.set_current_snapshot(
        table => 'production.events',
        snapshot_id => 1234567890
    )
""")
```

**Retention Configuration**:

```yaml
delta_lake:
  properties:
    delta.logRetentionDuration: "interval 365 days"  # Transaction log
    delta.deletedFileRetentionDuration: "interval 30 days"  # Data files
    delta.enableChangeDataFeed: "true"

iceberg:
  retention_policy:
    max_snapshot_age_ms: 31536000000  # 365 days
    min_snapshots_to_keep: 100
    max_ref_age_ms: 7776000000  # 90 days for branches/tags

hudi:
  timeline:
    hoodie.keep.min.commits: 20
    hoodie.keep.max.commits: 30
    hoodie.cleaner.commits.retained: 10
```

**Consequences**:
- **Benefits**: Complete audit trail; easy rollback from corruption; reproducible analytics; incremental processing (CDC); zero-copy snapshots (no data duplication)
- **Drawbacks**: Storage overhead until vacuum; metadata growth with many versions; retention policy complexity; once vacuumed, time travel to that version is impossible

**Known Uses**:
- **Financial services**: SOX compliance with 7-year retention, full audit trail maintained with <5% storage overhead
- **ML platform**: Reproducible model training with Iceberg named snapshots per model version, indefinite tag retention
- **Data quality debugging**: Hourly snapshots with 30-day retention enabled root cause identification by comparing before/after versions

---

### 6.5 Storage Best Practices Summary

1. **Schedule regular OPTIMIZE** for streaming and frequently updated tables (every 4-6 hours for hot data)
2. **Z-ORDER on high-cardinality columns** that appear frequently in WHERE clauses (2-4 columns max)
3. **Automate maintenance with policies** based on workload classification (streaming, batch, archive)
4. **Balance vacuum retention with time travel needs**: Minimum 7 days, longer for compliance
5. **Use time travel for audit trails** and reproducible analytics, not as a backup replacement
6. **Monitor file count and size**: Alert when avg file size < 64 MB or file count > 1000 per partition
7. **Enable Change Data Feed** for incremental processing patterns
8. **Create named snapshots** for critical milestones (model training, quarterly close, pre-migration)

These storage patterns ensure production-grade performance, cost efficiency, and operational resilience for lakehouse architectures at scale.

---

## Chapter 7: Serving Patterns

Serving patterns bridge the gap between lakehouse storage and diverse consumption workloads—BI dashboards, operational applications, machine learning models, and search engines. Gold-layer data is curated for analytics, but different use cases require specialized serving strategies optimized for latency, freshness, and access patterns. This chapter covers patterns that deliver data products to end users with production SLAs.

### 7.1 Dimensional Marts for BI

**Intent**: Build star/snowflake schema data marts optimized for BI tools (Tableau, Looker, PowerBI) with denormalized fact tables joined to conformed dimensions, enabling fast OLAP queries.

**Problem**: BI tools perform poorly on normalized operational schemas or raw lakehouse tables. Analysts need simple, intuitive models with pre-joined datasets and pre-aggregated metrics. How do we design BI-optimized data models?

**Solution**: Implement dimensional modeling (star or snowflake schemas) with fact tables (events, transactions) surrounded by dimension tables (customers, products, dates), materialized as Delta/Iceberg tables or views.

**Star Schema Example**:

```python
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("dimensional-mart").getOrCreate()

# Fact table: Sales transactions
fact_sales = spark.sql("""
    CREATE TABLE gold.fact_sales (
        sale_id BIGINT,
        sale_date DATE,
        customer_id INT,
        product_id INT,
        store_id INT,
        quantity INT,
        unit_price DECIMAL(10,2),
        discount_amount DECIMAL(10,2),
        total_amount DECIMAL(10,2),
        cost_amount DECIMAL(10,2)
    )
    USING delta
    PARTITIONED BY (sale_date)
""")

# Dimension: Customers
dim_customers = spark.sql("""
    CREATE TABLE gold.dim_customers (
        customer_id INT,
        customer_name STRING,
        customer_segment STRING,
        customer_tier STRING,
        signup_date DATE,
        lifetime_value DECIMAL(12,2)
    )
    USING delta
""")

# Dimension: Products
dim_products = spark.sql("""
    CREATE TABLE gold.dim_products (
        product_id INT,
        product_name STRING,
        category STRING,
        subcategory STRING,
        brand STRING,
        unit_cost DECIMAL(10,2)
    )
    USING delta
""")

# Dimension: Date (pre-populated dimension)
dim_date = spark.sql("""
    CREATE TABLE gold.dim_date (
        date_key DATE,
        day_of_week STRING,
        day_of_month INT,
        week_of_year INT,
        month_name STRING,
        quarter INT,
        year INT,
        is_weekend BOOLEAN,
        is_holiday BOOLEAN
    )
    USING delta
""")

# BI-optimized view with pre-joins
spark.sql("""
    CREATE VIEW gold.vw_sales_analysis AS
    SELECT
        f.sale_id,
        f.sale_date,
        d.year, d.quarter, d.month_name,
        c.customer_name, c.customer_segment,
        p.product_name, p.category, p.brand,
        f.quantity,
        f.total_amount,
        f.cost_amount,
        f.total_amount - f.cost_amount AS profit
    FROM gold.fact_sales f
    JOIN gold.dim_customers c ON f.customer_id = c.customer_id
    JOIN gold.dim_products p ON f.product_id = p.product_id
    JOIN gold.dim_date d ON f.sale_date = d.date_key
""")
```

**Pre-Aggregated Summary Tables**:

```python
# Aggregate: Daily sales by product category
spark.sql("""
    CREATE TABLE gold.agg_daily_sales_by_category (
        sale_date DATE,
        category STRING,
        total_revenue DECIMAL(15,2),
        total_profit DECIMAL(15,2),
        transaction_count BIGINT,
        avg_transaction_value DECIMAL(10,2)
    )
    USING delta
    PARTITIONED BY (sale_date)
""")

# Populate aggregate (run daily)
daily_agg = spark.sql("""
    INSERT INTO gold.agg_daily_sales_by_category
    SELECT
        f.sale_date,
        p.category,
        SUM(f.total_amount) AS total_revenue,
        SUM(f.total_amount - f.cost_amount) AS total_profit,
        COUNT(*) AS transaction_count,
        AVG(f.total_amount) AS avg_transaction_value
    FROM gold.fact_sales f
    JOIN gold.dim_products p ON f.product_id = p.product_id
    WHERE f.sale_date = current_date() - interval 1 day
    GROUP BY f.sale_date, p.category
""")
```

**Consequences**:
- **Benefits**: 10-100x faster BI queries; intuitive star schema for analysts; pre-joins eliminate complex query logic; pre-aggregates reduce compute costs
- **Drawbacks**: Storage overhead (denormalized data); slower writes (multiple table updates); aggregates need refresh; limited flexibility (schema changes costly)

**Known Uses**: Enterprise data warehouse with 50+ BI dashboards: Pre-aggregated star schema reduced dashboard load time from 45 seconds to <3 seconds, supporting 500+ concurrent users.

---

### 7.2 Feature Stores for Machine Learning

**Intent**: Centralize feature engineering, enable feature reuse across models, ensure training/serving consistency, and provide point-in-time correct features for ML pipelines.

**Problem**: ML teams reimplement features, training data differs from serving data (skew), feature pipelines are scattered across notebooks, and reproducibility is impossible. How do we operationalize feature engineering?

**Solution**: Implement a feature store with offline storage (Delta/Iceberg for training) and online storage (Redis/DynamoDB for low-latency serving), ensuring point-in-time correctness and versioning.

**Feature Store Architecture**:

```yaml
feature_store:
  offline_store:
    format: delta_lake
    location: s3://feature-store/offline/
    use_case: model training, batch inference
    latency: seconds to minutes

  online_store:
    format: redis
    use_case: real-time inference (<10ms)
    sync_frequency: continuous (CDC)

  feature_registry:
    catalog: Unity Catalog / Feast
    versioning: semantic versioning
    lineage: track transformations
```

**Feature Definition and Materialization**:

```python
from feast import FeatureView, Field, Entity
from feast.types import Float32, Int64, String
from datetime import timedelta

# Define entity
user_entity = Entity(
    name="user",
    join_keys=["user_id"]
)

# Define feature view
user_features = FeatureView(
    name="user_engagement_features",
    entities=[user_entity],
    ttl=timedelta(days=90),
    schema=[
        Field(name="pageviews_7d", dtype=Int64),
        Field(name="sessions_30d", dtype=Int64),
        Field(name="avg_session_duration_30d", dtype=Float32),
        Field(name="last_purchase_days_ago", dtype=Int64),
        Field(name="total_purchases_90d", dtype=Int64)
    ],
    source="delta_source_user_features"
)

# Materialize features to offline store (Delta)
spark.sql("""
    CREATE OR REPLACE TABLE feature_store.offline.user_engagement_features AS
    SELECT
        user_id,
        timestamp,
        COUNT(CASE WHEN event_timestamp >= timestamp - interval 7 days THEN 1 END) AS pageviews_7d,
        COUNT(DISTINCT CASE WHEN event_timestamp >= timestamp - interval 30 days THEN session_id END) AS sessions_30d,
        AVG(CASE WHEN event_timestamp >= timestamp - interval 30 days THEN session_duration_seconds END) AS avg_session_duration_30d,
        DATEDIFF(current_date(), MAX(purchase_date)) AS last_purchase_days_ago,
        COUNT(CASE WHEN purchase_date >= timestamp - interval 90 days THEN 1 END) AS total_purchases_90d
    FROM gold.events
    GROUP BY user_id, timestamp
""")

# Sync to online store (Redis) for real-time serving
from feast import FeatureStore

fs = FeatureStore(repo_path="/path/to/feature_repo")
fs.materialize_incremental(end_date=datetime.now())
```

**Point-in-Time Correct Joins**:

```python
# Training: Join features as they existed at prediction time
from feast import FeatureStore

fs = FeatureStore(repo_path="/path/to/feature_repo")

# Training labels with timestamps
training_data = spark.sql("""
    SELECT
        user_id,
        event_timestamp AS timestamp,
        converted AS label
    FROM gold.conversions
    WHERE event_date BETWEEN '2025-01-01' AND '2025-09-01'
""")

# Point-in-time join: Features as they existed at each event_timestamp
training_df = fs.get_historical_features(
    entity_df=training_data.toPandas(),
    features=[
        "user_engagement_features:pageviews_7d",
        "user_engagement_features:sessions_30d",
        "user_engagement_features:avg_session_duration_30d"
    ]
).to_df()

# Inference: Get latest features from online store (<10ms)
online_features = fs.get_online_features(
    features=[
        "user_engagement_features:pageviews_7d",
        "user_engagement_features:sessions_30d"
    ],
    entity_rows=[{"user_id": "user_12345"}]
).to_dict()
```

**Consequences**:
- **Benefits**: Feature reuse across teams; training/serving consistency (no skew); point-in-time correctness; feature versioning and lineage; <10ms online serving
- **Drawbacks**: Infrastructure complexity (offline + online stores); CDC sync overhead; feature backfilling expensive; requires cultural shift to centralized features

**Known Uses**: Recommendation system with 500+ features: Feature store reduced feature engineering time from weeks to days, eliminated training/serving skew, and achieved <5ms inference latency.

---

### 7.3 Search Index Synchronization

**Intent**: Synchronize lakehouse data to search engines (Elasticsearch, OpenSearch) for full-text search, faceted search, and real-time search-driven applications.

**Problem**: Lakehouse tables are optimized for analytical queries, not full-text search. Applications need millisecond search latency, fuzzy matching, and relevance ranking. How do we keep search indexes in sync with lakehouse data?

**Solution**: Implement CDC-based sync pipelines or incremental batch indexing that propagate lakehouse changes to search indexes with minimal latency.

**CDC-Based Sync (Near Real-Time)**:

```python
from pyspark.sql import functions as F

# Read CDC stream from Delta (Change Data Feed enabled)
cdc_stream = spark.readStream \
    .format("delta") \
    .option("readChangeData", True) \
    .option("startingVersion", last_indexed_version) \
    .table("gold.products")

# Transform to Elasticsearch format
es_docs = cdc_stream.select(
    F.col("product_id").alias("_id"),
    F.struct(
        "product_id",
        "product_name",
        "description",
        "category",
        "price",
        "tags",
        "updated_at"
    ).alias("doc")
).select(
    "_id",
    F.to_json("doc").alias("json")
)

# Write to Elasticsearch
es_docs.writeStream \
    .format("org.elasticsearch.spark.sql") \
    .option("es.resource", "products/_doc") \
    .option("es.nodes", "elasticsearch.example.com") \
    .option("es.mapping.id", "_id") \
    .option("checkpointLocation", "s3://checkpoints/es_sync/") \
    .start()
```

**Incremental Batch Indexing**:

```python
# Track last indexed timestamp
last_indexed_timestamp = get_last_indexed_timestamp()

# Read updated records
updated_products = spark.read.table("gold.products") \
    .filter(F.col("updated_at") > last_indexed_timestamp)

# Transform and bulk index to Elasticsearch
from elasticsearch import Elasticsearch, helpers

es_client = Elasticsearch(["https://elasticsearch.example.com"])

docs = updated_products.collect()
actions = [
    {
        "_index": "products",
        "_id": row["product_id"],
        "_source": {
            "product_name": row["product_name"],
            "description": row["description"],
            "category": row["category"],
            "price": row["price"],
            "tags": row["tags"]
        }
    }
    for row in docs
]

helpers.bulk(es_client, actions)

# Update checkpoint
update_last_indexed_timestamp(updated_products.agg(F.max("updated_at")).collect()[0][0])
```

**Full Reindex with Alias Swap**:

```python
# Create new index with timestamp
new_index = f"products_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

# Index all data to new index
all_products = spark.read.table("gold.products")

# Bulk index (implementation as above)
bulk_index_to_elasticsearch(all_products, index_name=new_index)

# Swap alias to new index (zero-downtime)
es_client.indices.update_aliases(body={
    "actions": [
        {"remove": {"index": "products_*", "alias": "products"}},
        {"add": {"index": new_index, "alias": "products"}}
    ]
})

# Delete old indices (keep last 2)
cleanup_old_indices(prefix="products_", keep_count=2)
```

**Consequences**:
- **Benefits**: Full-text search on lakehouse data; <100ms search latency; near real-time updates with CDC; supports fuzzy matching, facets, highlighting
- **Drawbacks**: Dual storage (lakehouse + search index); eventual consistency (lag); index maintenance overhead; requires Elasticsearch expertise

**Known Uses**: E-commerce product search: CDC-based sync maintained <30s freshness, supporting 10K searches/sec with <50ms p95 latency.

---

### 7.4 Near Real-Time BI Aggregates

**Intent**: Pre-compute and continuously update aggregate tables optimized for BI dashboards, providing sub-second query performance on near real-time data.

**Problem**: Business users demand real-time dashboards with <1 second response times. Raw event data (billions of rows) is too large to query directly in BI tools. How do we serve low-latency analytical queries on large datasets with near real-time freshness?

**Solution**: Implement streaming aggregation pipelines that continuously materialize and update aggregate tables at multiple granularities (minute, hour, day).

**Multi-Granularity Aggregates**:

```python
from pyspark.sql import functions as F
from pyspark.sql.functions import window

# Read streaming transactions
transactions = spark.readStream \
    .format("delta") \
    .table("gold.transactions") \
    .withWatermark("event_timestamp", "1 minute")

# 1-minute granularity aggregates
revenue_by_minute = transactions \
    .groupBy(
        window(F.col("event_timestamp"), "1 minute"),
        "product_category",
        "region"
    ) \
    .agg(
        F.sum("amount").alias("revenue"),
        F.count("*").alias("transaction_count"),
        F.avg("amount").alias("avg_transaction_value")
    ) \
    .select(
        F.col("window.start").alias("minute"),
        "product_category",
        "region",
        "revenue",
        "transaction_count",
        "avg_transaction_value"
    )

# Write to serving table
revenue_by_minute.writeStream \
    .format("delta") \
    .outputMode("update") \
    .option("checkpointLocation", "s3://checkpoints/revenue_minute/") \
    .toTable("serving.revenue_by_minute")
```

**Incremental Aggregate Refresh (Hourly from Minute)**:

```python
from delta.tables import DeltaTable

# Read new minute-level aggregates since last refresh
watermark = get_last_watermark('serving.revenue_by_hour')

new_data = spark.read.table("serving.revenue_by_minute") \
    .filter(F.col("minute") > watermark) \
    .groupBy(
        F.date_trunc("hour", "minute").alias("hour"),
        "product_category",
        "region"
    ) \
    .agg(
        F.sum("revenue").alias("revenue"),
        F.sum("transaction_count").alias("transaction_count"),
        F.avg("avg_transaction_value").alias("avg_transaction_value")
    )

# Merge into hourly table
target = DeltaTable.forName(spark, "serving.revenue_by_hour")

target.alias("target").merge(
    new_data.alias("source"),
    "target.hour = source.hour AND " +
    "target.product_category = source.product_category AND " +
    "target.region = source.region"
).whenMatchedUpdate(set={
    "revenue": F.col("target.revenue") + F.col("source.revenue"),
    "transaction_count": F.col("target.transaction_count") + F.col("source.transaction_count")
}).whenNotMatchedInsertAll().execute()

update_watermark("serving.revenue_by_hour", new_data.agg(F.max("hour")).collect()[0][0])
```

**Consequences**:
- **Benefits**: Sub-second query response (<500ms); 10-100x cost reduction vs. scanning raw data; near real-time freshness (seconds to minutes); predictable performance
- **Drawbacks**: Storage overhead (2-10x duplication); update complexity (incremental merge logic); cardinality explosion with high-cardinality dimensions; staleness (lag by update interval)

**Known Uses**: CEO dashboard showing revenue by product/region updated every 30 seconds: Streaming aggregates achieved <500ms query latency and 95% cost reduction vs. scanning raw transactions.

---

### 7.5 API Facades over Lakehouse Data

**Intent**: Expose lakehouse data through REST/GraphQL APIs with authentication, rate limiting, caching, and SLAs for application-friendly access.

**Problem**: Applications need programmatic access to lakehouse data. BI tools and SQL are not suitable for mobile apps, web services, or microservices. Direct lakehouse access violates security boundaries. How do we provide fast, secure API access?

**Solution**: Implement multi-tier API architecture with caching, query optimization, and async patterns, exposing lakehouse data through well-designed REST/GraphQL endpoints.

**Synchronous API with Caching**:

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import redis
import json
from trino.dbapi import connect

app = FastAPI()
cache = redis.Redis(host='localhost', port=6379, decode_responses=True)

class Product(BaseModel):
    product_id: str
    name: str
    category: str
    price: float

@app.get("/api/v1/products/{product_id}", response_model=Product)
async def get_product(product_id: str):
    """Get product by ID with caching"""

    # Check cache (5 min TTL)
    cache_key = f"product:{product_id}"
    cached = cache.get(cache_key)
    if cached:
        return json.loads(cached)

    # Query lakehouse via Trino
    conn = connect(host='trino.example.com', port=8080, catalog='lakehouse', schema='gold')
    cursor = conn.cursor()
    cursor.execute(
        "SELECT product_id, name, category, price FROM products WHERE product_id = ?",
        (product_id,)
    )
    row = cursor.fetchone()

    if not row:
        raise HTTPException(status_code=404, detail="Product not found")

    product = Product(product_id=row[0], name=row[1], category=row[2], price=row[3])

    # Cache result
    cache.setex(cache_key, 300, product.json())

    return product
```

**Async Query API for Large Results**:

```python
from fastapi import BackgroundTasks
from uuid import uuid4
import boto3

class QueryJob(BaseModel):
    job_id: str
    status: str  # pending, running, completed, failed
    created_at: str
    result_url: Optional[str] = None

jobs_db = {}  # In production: Redis or DynamoDB

@app.post("/api/v1/reports/sales", response_model=QueryJob)
async def create_sales_report(
    start_date: str,
    end_date: str,
    background_tasks: BackgroundTasks
):
    """Submit async sales report query"""

    job_id = str(uuid4())
    job = QueryJob(
        job_id=job_id,
        status="pending",
        created_at=datetime.utcnow().isoformat()
    )
    jobs_db[job_id] = job

    # Submit background task
    background_tasks.add_task(execute_sales_report, job_id, start_date, end_date)

    return job

def execute_sales_report(job_id: str, start_date: str, end_date: str):
    """Execute query and store results in S3"""
    try:
        jobs_db[job_id].status = "running"

        # Execute query on lakehouse
        conn = connect(host='trino.example.com', port=8080, catalog='lakehouse', schema='gold')
        cursor = conn.cursor()

        query = """
            SELECT region, product_category,
                   SUM(revenue) as total_revenue,
                   COUNT(*) as transaction_count
            FROM transactions
            WHERE date BETWEEN ? AND ?
            GROUP BY region, product_category
        """
        cursor.execute(query, (start_date, end_date))

        # Store results in S3
        s3 = boto3.client('s3')
        results = [
            {'region': row[0], 'category': row[1], 'revenue': row[2], 'count': row[3]}
            for row in cursor.fetchall()
        ]

        s3.put_object(
            Bucket='api-results',
            Key=f"api-results/{job_id}/results.json",
            Body=json.dumps(results)
        )

        jobs_db[job_id].status = "completed"
        jobs_db[job_id].result_url = f"/api/v1/jobs/{job_id}/results"

    except Exception as e:
        jobs_db[job_id].status = "failed"
        jobs_db[job_id].error = str(e)

@app.get("/api/v1/jobs/{job_id}", response_model=QueryJob)
async def get_job_status(job_id: str):
    """Get job status"""
    if job_id not in jobs_db:
        raise HTTPException(status_code=404, detail="Job not found")
    return jobs_db[job_id]
```

**Consequences**:
- **Benefits**: Developer-friendly REST/GraphQL APIs; <100ms response with caching; fine-grained authentication and rate limiting; versioning decouples from schema changes
- **Drawbacks**: Infrastructure complexity (API gateway, cache, query engine); staleness from caching; cost (API infrastructure + query execution); limited expressiveness vs. SQL

**Known Uses**: E-commerce product API (mobile app): REST API with Redis cache achieved 50ms p95 latency, 95% cache hit rate, supporting 1000 RPS.

---

### 7.6 Serving Patterns Summary

1. **Dimensional marts** optimize for BI tools with star schemas and pre-aggregated metrics
2. **Feature stores** centralize ML features, ensuring training/serving consistency and <10ms online serving
3. **Search index sync** enables full-text search on lakehouse data with near real-time CDC updates
4. **Real-time aggregates** provide sub-second dashboard queries with streaming materialization
5. **API facades** expose lakehouse data through REST/GraphQL with caching and authentication

Choose serving patterns based on consumption requirements:
- **BI dashboards** → Dimensional marts + real-time aggregates
- **ML models** → Feature stores (offline + online)
- **Search applications** → Elasticsearch sync
- **Mobile/web apps** → REST APIs with caching
- **Partner integrations** → Async query APIs with rate limiting

---

**End of Part 2: Data Lifecycle Patterns**

Part 2 has explored the complete data lifecycle—from ingestion through transformation, storage optimization, and serving. These patterns form the operational backbone of production data platforms, enabling scalable, cost-efficient, and reliable data products.

**Part 3** will cover Operational Excellence (monitoring, data quality, orchestration, security, and platform governance).

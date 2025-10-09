# Prompt: Create a Comprehensive Guide to Data Engineering

## Objective
Create a book-style markdown document titled "guide-to-data-engineering.md" that serves as a comprehensive introduction to modern data engineering concepts, patterns, and best practices. The guide should be educational, practical, and suitable for engineers ranging from intermediate to advanced levels.

## Source Material
The guide must be based on the following existing taxonomy and patterns:

### Available Resources
- **Taxonomy Index**: `/Users/igor/code/data-eng-schema/taxonomy/02-taxonomy-index.yaml`
  - 65 patterns across 9 categories
  - 13 anti-patterns
  - Cross-cutting concerns mapping

- **Glossary**: `/Users/igor/code/data-eng-schema/taxonomy/01-glossary.md`
  - 76 comprehensive term definitions

- **Pattern Files**: `/Users/igor/code/data-eng-schema/taxonomy/patterns/[category]/*.yaml`
  - Categories: core, ingestion, transformation, storage, serving, governance, observability, reliability, cost

- **Anti-Patterns**: `/Users/igor/code/data-eng-schema/taxonomy/anti-patterns/*.yaml`

- **Overview**: `/Users/igor/code/data-eng-schema/taxonomy/00-overview.md`

## Structure Requirements

### Part 1: Foundations (Chapters 1-3)
**Chapter 1: Introduction to Modern Data Engineering**
- Evolution of data engineering (batch → real-time)
- Key principles: reliability, scalability, maintainability
- The data engineering lifecycle
- Reference glossary terms: pipeline, data lake, lakehouse, medallion architecture

**Chapter 2: Core Concepts and Foundational Patterns**
- Idempotency and retryability (pat-idempotent, pat-retryable)
- Exactly-once semantics and deduplication (pat-exactly-once, pat-deduplication)
- Schema management: enforcement vs. flexibility (pat-schema-enforcement, pat-contract-evolution)
- Partitioning and compaction (pat-partitioning-strategies, pat-compaction)
- Explain: why these are "traits" that other patterns depend on

**Chapter 3: Architecture Patterns**
- Medallion architecture (bronze/silver/gold) (pat-medallion-lakehouse)
- Batch vs. micro-batch vs. streaming continuum (pat-batch-microbatch-continuum)
- Dimensional modeling fundamentals (pat-dimensional-modeling)
- CQRS and read models (pat-cqrs-read-model)

### Part 2: Data Lifecycle Patterns (Chapters 4-7)

**Chapter 4: Ingestion Patterns**
- Introduction to ingestion challenges
- File-based ingestion (pat-file-drop-microbatch)
- Streaming ingestion (pat-streaming-ingest)
  - Kafka, Kinesis, Pub/Sub
  - Watermarking and late arrivals (pat-watermarking, pat-late-arrival-handling)
- API patterns (pat-api-pull, pat-webhook-sink)
- Change Data Capture (pat-cdc-log-based, pat-cdc-change-tables, pat-outbox-cdc)
- Advanced: Multi-region and edge patterns (pat-multi-region-ingest, pat-edge-batching)
- Backpressure management (pat-backpressure-strategies)
- **Anti-pattern**: Dual write (apn-dual-write)

**Chapter 5: Transformation Patterns**
- Basic transformations (pat-map-filter)
- Join strategies:
  - Broadcast joins (pat-join-broadcast)
  - Bucketed joins (pat-join-bucketed)
  - Temporal joins (pat-temporal-joins)
- Aggregations and windowing (pat-windowed-aggregation)
- Slowly Changing Dimensions (pat-scd-type1, pat-scd-type2, pat-scd-type6)
- Merge/Upsert operations (pat-merge-upsert)
- CDC joins (pat-change-data-joins)
- Special cases: GDPR erasure (pat-gdpr-erase), debug sampling (pat-debug-sampling)

**Chapter 6: Storage Patterns**
- Lakehouse table formats: Delta, Iceberg, Hudi
  - Maintenance patterns (pat-delta-lake-maintenance, pat-iceberg-maintenance, pat-hudi-maintenance)
- Optimization techniques:
  - Z-order and clustering (pat-zorder-clustering)
  - Vacuum and optimize policies (pat-vacuum-optimize-policies)
- Time-travel and versioning (pat-time-travel)
- Snapshot export and archival (pat-snapshot-export)
- Format migration strategies (pat-format-migration)
- **Anti-patterns**: Missing compaction (ant-missing-compaction), global mutable table (ant-global-mutable-table)

**Chapter 7: Serving Patterns**
- Dimensional data marts (pat-dimensional-mart)
- Feature stores (pat-feature-store-materialization)
- Search index sync (pat-search-index-sync)
- Real-time aggregates (pat-near-realtime-bi-aggregates)
- API façades (pat-api-facade-lakehouse)

### Part 3: Cross-Cutting Concerns (Chapters 8-11)

**Chapter 8: Governance and Compliance**
- Data contracts (pat-data-contract)
- Schema evolution policies (pat-schema-evolution-policy)
- Catalog registration and discovery (pat-catalog-registration)
- Access control patterns:
  - Access tiers and RLS (pat-access-tiers)
  - Purpose-based access control (pat-purpose-based-access-control)
- Privacy patterns (pat-differential-privacy-sketch)
- Retention policies (pat-retention-policy)
- Lineage capture (pat-lineage-capture)
- **Anti-patterns**: Schema-on-read abuse (ant-schema-on-read-abuse), schema-on-write everywhere (ant-schema-on-write-everywhere)

**Chapter 9: Observability and Data Quality**
- Quality checks framework (pat-quality-checks-defaults)
- Freshness monitoring (pat-freshness-check)
- Completeness validation (pat-completeness-check)
- Drift detection (pat-drift-detection)
- Anomaly detection (pat-anomaly-detection)
- Lineage visualization (pat-lineage-visualization)
- SLA/SLO management (pat-data-sla-slo)
- Lineage completeness metrics (pat-lineage-completeness-metric)
- **Anti-pattern**: Silent drift (ant-silent-drift)

**Chapter 10: Reliability and Fault Tolerance**
- Exactly-once semantics deep dive (pat-exactly-once)
- Transactional sinks (pat-exactly-once-transactional-sinks)
- Error handling:
  - Dead-letter queues (pat-dlq)
  - Poison pill handling (pat-poison-pill-handling)
- Circuit breakers (pat-circuit-breaker, pat-circuit-breaker-data-pipelines)
- Replay and backfill strategies (pat-replay-backfill)
- **Anti-pattern**: No DLQ (ant-no-dlq)

**Chapter 11: Cost Optimization**
- Storage tiering strategies (pat-storage-tiering)
- Sampling techniques (pat-sampling)
- Caching strategies (pat-cache-before-compute)
- Compute optimization:
  - Spot/fleet strategies (pat-spot-fleet)
  - Workload rightsizing (pat-workload-rightsizing)
  - Auto-stop/auto-resume (pat-auto-stop-resume)

### Part 4: Advanced Topics (Chapter 12)

**Chapter 12: Building Production-Grade Pipelines**
- Combining patterns: case studies from known_uses
- Pattern selection decision tree
- Common anti-patterns to avoid (summary)
- Testing strategies
- Monitoring and alerting best practices
- Evolution and migration strategies

### Part 5: Reference (Chapter 13)

**Chapter 13: Pattern Catalog Quick Reference**
- Organized by category with brief summaries
- Cross-cutting concerns matrix
- Pattern relationship diagram (conceptual)
- When to use which pattern (decision guide)

## Writing Guidelines

### Style and Tone
- **Pedagogical**: Build concepts progressively from simple to complex
- **Practical**: Every concept should include real-world examples from pattern files
- **Concise but comprehensive**: Aim for clarity over verbosity
- **Technical**: Use precise terminology from the glossary
- **Engaging**: Include code snippets, diagrams (described), and scenario-based examples

### Content Requirements

1. **For Each Pattern Discussed**:
   - Explain the **intent** and **problem** it solves
   - Describe the **context** where it applies
   - Present the **solution** approach
   - Discuss **tradeoffs** and **consequences** (benefits and drawbacks)
   - Provide **applicability** guidance (use_when/avoid_when)
   - Include at least one **known_uses** example from the pattern file
   - Cross-reference **related_patterns**

2. **For Each Anti-Pattern**:
   - Explain why it's problematic (consequences)
   - Provide **typical_implementation** example
   - Show **alternatives** (which patterns solve it)
   - Explain **detection** strategies
   - Provide **remediation** steps

3. **Code Examples**:
   - Extract examples from pattern YAML files where available
   - Create illustrative pseudocode or SQL examples
   - Show before/after for anti-patterns → patterns

4. **Diagrams (Described)**:
   - Describe architectural diagrams in text (e.g., "Producer → Kafka → Consumer → Delta Lake")
   - Use ASCII art for simple flows where helpful
   - Reference the structure section from patterns

5. **Cross-References**:
   - Link to glossary terms using **bold** on first use in each chapter
   - Reference pattern UIDs in format `(pat-idempotent)`
   - Cross-reference related chapters and sections

### Metadata
Include frontmatter:
```yaml
---
version: 0.2.0
status: draft
last_updated: 2025-10-09
source: Based on Data Engineering Taxonomy v0.2.0
audience: [intermediate-engineers, senior-engineers, architects]
estimated_reading_time: 4-6 hours
---
```

### Length Guidelines
- Aim for 30,000-50,000 words total
- Each chapter: 2,000-5,000 words
- Balance depth with readability
- Use subsections and clear headings for navigation

## Deliverable
A single comprehensive markdown file: `guide-to-data-engineering.md`

The guide should be:
1. **Self-contained**: Readable without external references (though citing patterns is fine)
2. **Educational**: Suitable for onboarding or self-study
3. **Reference-worthy**: Useful for looking up specific patterns and concepts
4. **Accurate**: All content must be derived from the taxonomy files
5. **Practical**: Include actionable guidance and real-world context

## Instructions for Execution
1. Read all relevant taxonomy files (overview, glossary, pattern YAMLs, anti-pattern YAMLs)
2. Extract key information from each pattern
3. Organize content according to the structure above
4. Write each chapter, ensuring smooth transitions and progressive complexity
5. Include examples, code snippets, and practical guidance throughout
6. Add cross-references between chapters and to pattern UIDs
7. Review for consistency, completeness, and accuracy
8. Format as clean, readable markdown with proper heading hierarchy

## Quality Checklist
- [ ] All 65 patterns are covered (at minimum, mentioned with context)
- [ ] All 13 anti-patterns are explained with alternatives
- [ ] Glossary terms are used consistently and defined on first use
- [ ] Examples are drawn from actual known_uses in pattern files
- [ ] Tradeoffs and applicability guidance is preserved from source patterns
- [ ] Cross-cutting concerns (exactly-once, data quality, lakehouse, streaming, governance) are explained
- [ ] Progressive complexity: foundational → lifecycle → advanced
- [ ] Each chapter has clear learning objectives
- [ ] Practical, actionable content throughout
- [ ] Clean markdown formatting with proper heading hierarchy

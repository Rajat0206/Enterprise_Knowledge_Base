# Engineering Tech Talk - Building Scalable Event Systems

**Meeting Type:** Tech Talk
**Date:** July 23, 2024
**Time:** 12:00 PM - 1:00 PM CT
**Location:** Zoom + Austin Office (Room 3A)
**Speaker:** Alex Thompson, Data Platform Lead

---

## Overview

Monthly engineering tech talk series. This session covers the architecture and lessons learned building DataLens's event ingestion system that handles 14 million events per second.

---

## Attendance

- **In-person:** 35
- **Remote:** 67
- **Recording:** Available in Engineering Wiki

---

## Talk Summary

### Problem Statement

**Original Challenge (2022):**
- 500K events/second capacity
- Single region
- 10-second ingestion latency
- Monolithic processor

**2024 Requirements:**
- 20M+ events/second capacity
- Multi-region
- <1 second latency
- Horizontal scaling

---

### Architecture Evolution

#### V1: Monolithic (2022)

```
Clients → Load Balancer → API Server → Kafka → Processor → Elasticsearch
```

**Problems:**
- Processor was bottleneck
- Kafka partition limits
- Single point of failure
- Hard to scale

#### V2: Distributed (2023)

```
Clients → Regional LB → API Gateway → Kafka (partitioned) →
  Stream Processor Fleet → ClickHouse
```

**Improvements:**
- 10x throughput
- Regional deployment
- Horizontal scaling

#### V3: Current (2024)

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Clients   │────►│  Edge POPs  │────►│  Regional   │
│             │     │  (50 locs)  │     │  Ingesters  │
└─────────────┘     └─────────────┘     └──────┬──────┘
                                               │
                    ┌──────────────────────────┼──────────────────────────┐
                    │                          ▼                          │
              ┌─────┴─────┐              ┌───────────┐              ┌─────┴─────┐
              │   Kafka   │              │   Kafka   │              │   Kafka   │
              │  US-West  │              │  US-East  │              │  EU-West  │
              └─────┬─────┘              └─────┬─────┘              └─────┬─────┘
                    │                          │                          │
                    ▼                          ▼                          ▼
              ┌───────────┐              ┌───────────┐              ┌───────────┐
              │   Flink   │              │   Flink   │              │   Flink   │
              │  Cluster  │              │  Cluster  │              │  Cluster  │
              └─────┬─────┘              └─────┬─────┘              └─────┬─────┘
                    │                          │                          │
                    └──────────────────────────┼──────────────────────────┘
                                               ▼
                                        ┌─────────────┐
                                        │ ClickHouse  │
                                        │  (Global)   │
                                        └─────────────┘
```

---

### Key Technical Decisions

#### 1. Kafka Partitioning Strategy

**Problem:** Hot partitions with customer-key partitioning

**Solution:** Two-level partitioning
```
Level 1: Region → Kafka Cluster
Level 2: Hash(customer_id + random_suffix) → Partition
```

**Result:** Even distribution, 99th percentile partition size within 10% of mean

#### 2. Stream Processing with Flink

**Why Flink over alternatives:**

| Requirement | Kafka Streams | Spark Streaming | Flink |
|-------------|---------------|-----------------|-------|
| Latency | Good | Poor | Excellent |
| Exactly-once | Yes | Yes | Yes |
| State management | Limited | Limited | Excellent |
| Backpressure | Manual | Automatic | Automatic |
| Windowing | Basic | Basic | Advanced |

**Our Flink configuration:**
- 500 task managers
- 2GB heap per task
- RocksDB state backend
- Incremental checkpoints every 30s

#### 3. ClickHouse for Analytics

**Why ClickHouse:**
- Column-oriented (perfect for metrics)
- Compression: 10:1 ratio
- Fast aggregations
- SQL-compatible

**Schema design:**
```sql
CREATE TABLE events (
    timestamp DateTime64(3),
    customer_id UInt64,
    service String,
    metric_name LowCardinality(String),
    metric_value Float64,
    tags Map(String, String)
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(timestamp)
ORDER BY (customer_id, service, timestamp);
```

---

### Scaling Lessons

#### Lesson 1: Backpressure is Your Friend

**Wrong approach:** Drop events when overloaded
**Right approach:** Propagate backpressure to clients

We implemented:
- Client-side buffering (30s)
- Exponential backoff
- Circuit breakers
- Load shedding (only when necessary)

**Result:** Zero data loss during traffic spikes

#### Lesson 2: Schema Evolution Matters

**Problem:** Schema changes breaking consumers

**Solution:** Schema registry with compatibility checks

```
Schema Registry
├── Forward compatible (add fields ok)
├── Backward compatible (remove fields ok)
└── Full compatible (both)
```

We use forward compatibility: new fields can be added, old fields cannot be removed.

#### Lesson 3: Observability of Observability

**You must monitor your monitoring system:**

Key metrics we track:
- Ingestion lag (by region, customer)
- Processing latency (p50, p95, p99)
- Kafka consumer lag
- ClickHouse query performance
- Error rates by stage

**Alert hierarchy:**
1. Customer-impacting issues → PagerDuty
2. System degradation → Slack
3. Anomalies → Daily review

---

### Performance Results

| Metric | V1 (2022) | V3 (2024) | Improvement |
|--------|-----------|-----------|-------------|
| Throughput | 500K/s | 14M/s | 28x |
| Latency (p50) | 5s | 200ms | 25x |
| Latency (p99) | 30s | 800ms | 37x |
| Storage efficiency | 100% | 10% | 10x |
| Cost per event | $0.001 | $0.00008 | 12x |

---

### Future Directions

1. **Edge processing:** Aggregate at POPs before sending to central
2. **Adaptive sampling:** Smart sampling based on patterns
3. **Real-time ML:** Anomaly detection in stream
4. **ClickHouse improvements:** Tiered storage, faster joins

---

## Q&A Highlights

**Q: How do you handle late-arriving events?**
A: We have a 24-hour late arrival window. Events within window are processed normally. Beyond that, they go to a separate "late" stream for batch processing.

**Q: What's your failure recovery strategy?**
A: Kafka provides durability. Flink checkpoints every 30s. Recovery from checkpoint takes ~2 minutes. During recovery, events queue in Kafka.

**Q: How do you handle schema changes in ClickHouse?**
A: We use materialized views for schema changes. Old data stays in old schema, new data writes to new schema, queries union both.

**Q: What's your testing strategy?**
A: We run shadow traffic in staging at 10% of production volume. Load tests before major changes. Chaos engineering monthly.

---

## Resources

- **Slides:** [Engineering Wiki/Tech Talks](link)
- **Recording:** [Video Library](link)
- **Architecture doc:** [ADR-2024-003](link)
- **Code:** `/platform/event-ingestion` in monorepo

---

## Upcoming Tech Talks

| Date | Topic | Speaker |
|------|-------|---------|
| Aug 27 | AI Code Review: Behind the Scenes | Kevin O'Brien |
| Sep 24 | Multi-Region Kubernetes | Maria Santos |
| Oct 22 | Frontend Performance at Scale | James Lee |

---

*Distribution: Engineering*

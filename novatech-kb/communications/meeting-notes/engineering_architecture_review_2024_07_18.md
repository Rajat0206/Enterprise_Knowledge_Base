# Architecture Review Board Meeting

**Meeting Type:** Architecture Review
**Date:** July 18, 2024
**Time:** 10:00 AM - 12:00 PM CT
**Location:** Zoom
**Facilitator:** James Liu, Chief Architect

---

## Attendees

- James Liu (Chief Architect)
- David Park (VP Engineering)
- Ryan Chen (Engineering Manager, AI)
- Maria Santos (Engineering Manager, Platform)
- Kevin O'Brien (Staff Engineer, CloudForge)
- Priya Patel (Staff Engineer, DevPipeline)
- Alex Wong (Staff Engineer, Security)

---

## Agenda

1. API Gateway Migration Proposal
2. AI Infrastructure Architecture
3. Multi-tenant Database Sharding
4. Tech Debt Review

---

## 1. API Gateway Migration Proposal

**Presenter:** Kevin O'Brien

### Current State

- Kong API Gateway (self-managed)
- 15,000+ requests/second at peak
- 4 dedicated instances
- Manual scaling and updates

### Challenges

- High operational overhead
- Version updates require downtime
- Limited observability
- Scaling lag during traffic spikes

### Proposed Architecture

Migrate to AWS API Gateway + Lambda authorizers:

```
┌─────────────┐     ┌──────────────────┐     ┌─────────────┐
│   Client    │────▶│  AWS API Gateway │────▶│  Services   │
└─────────────┘     └──────────────────┘     └─────────────┘
                           │
                    ┌──────┴──────┐
                    │   Lambda    │
                    │ Authorizer  │
                    └─────────────┘
```

### Benefits

| Aspect | Current | Proposed | Improvement |
|--------|---------|----------|-------------|
| Availability | 99.9% | 99.99% | +10x |
| Scaling | Manual | Automatic | N/A |
| Latency (p50) | 12ms | 8ms | -33% |
| Operations | High | Low | Significant |
| Cost | $45K/mo | $32K/mo | -29% |

### Migration Plan

| Phase | Scope | Timeline |
|-------|-------|----------|
| 1 | Non-production environments | Aug 2024 |
| 2 | Internal APIs | Sep 2024 |
| 3 | Customer-facing APIs (10%) | Oct 2024 |
| 4 | Full migration | Nov 2024 |

### Risks & Mitigations

| Risk | Mitigation |
|------|------------|
| Vendor lock-in | Abstract behind interface |
| Feature gaps | Custom Lambda functions |
| Migration errors | Shadow traffic, gradual rollout |
| Cost overrun | Budget alerts, usage monitoring |

### Discussion

**David Park:** "What's the rollback plan?"

**Kevin:** "We'll maintain Kong in warm standby through Phase 4. DNS failback within 5 minutes."

**Alex Wong:** "Security review needed for Lambda authorizer code. Let's schedule for next week."

**James Liu:** "Need to ensure WebSocket support for real-time features."

### Decision

**APPROVED** with conditions:
1. Security review completed before Phase 2
2. Performance benchmarks validated in non-prod
3. Detailed rollback runbook documented

---

## 2. AI Infrastructure Architecture

**Presenter:** Ryan Chen

### Requirements

- Support ML model inference at scale
- Low latency (<100ms p99)
- Cost-effective GPU utilization
- Multi-region deployment

### Proposed Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     AI Gateway Service                       │
│  - Request routing  - Rate limiting  - Model versioning     │
└─────────────────────────────────────────────────────────────┘
                              │
         ┌────────────────────┼────────────────────┐
         ▼                    ▼                    ▼
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│  Model Cluster  │  │  Model Cluster  │  │  Model Cluster  │
│  (us-west-2)    │  │  (us-east-1)    │  │  (eu-west-1)    │
│  - GPU nodes    │  │  - GPU nodes    │  │  - GPU nodes    │
│  - Auto-scaling │  │  - Auto-scaling │  │  - Auto-scaling │
└─────────────────┘  └─────────────────┘  └─────────────────┘
```

### Technology Stack

| Component | Technology | Reason |
|-----------|------------|--------|
| Model serving | TensorRT + Triton | Performance |
| Orchestration | Kubernetes (EKS) | Existing infra |
| GPU instances | g5.xlarge | Cost/performance |
| Model registry | MLflow | Versioning |
| Monitoring | Prometheus + custom | Observability |

### Scaling Strategy

| Load Level | GPU Nodes | Auto-scale |
|------------|-----------|------------|
| Low | 2 per region | <1000 RPM |
| Medium | 6 per region | 1000-5000 RPM |
| High | 12 per region | >5000 RPM |

### Cost Estimate

| Item | Monthly Cost |
|------|-------------|
| GPU instances (6 per region × 3) | $54,000 |
| Data transfer | $8,000 |
| Storage (models, cache) | $3,000 |
| **Total** | **$65,000** |

### Discussion

**Maria Santos:** "How do we handle model updates without downtime?"

**Ryan:** "Blue-green deployment with traffic shifting. New model serves shadow traffic first, then gradual cutover."

**James Liu:** "What's the fallback if GPU capacity is exhausted?"

**Ryan:** "Queue with backpressure, graceful degradation to simplified models, and burst to spot instances."

**David Park:** "Cost seems high. Can we optimize?"

**Ryan:** "We'll start with 50% capacity and scale based on demand. Spot instances for batch workloads could save 60%."

### Decision

**APPROVED** with modifications:
1. Start with us-west-2 and us-east-1 only
2. Add eu-west-1 based on EMEA demand
3. Use spot instances for non-critical workloads
4. Monthly cost review for first 6 months

---

## 3. Multi-tenant Database Sharding

**Presenter:** Maria Santos

### Current State

- Single PostgreSQL cluster per region
- 2.5TB total data
- 850 tenants
- Growing 15% monthly

### Challenge

- Largest tenants causing noisy neighbor issues
- Approaching storage limits
- Backup/restore times increasing
- Query performance degrading

### Proposed Strategy

Horizontal sharding by tenant ID:

```
┌─────────────────────────────────────────────────┐
│              Application Layer                   │
│         (Tenant-aware query routing)            │
└─────────────────────────────────────────────────┘
                      │
    ┌─────────────────┼─────────────────┐
    ▼                 ▼                 ▼
┌─────────┐     ┌─────────┐     ┌─────────┐
│ Shard 1 │     │ Shard 2 │     │ Shard 3 │
│ 0-299   │     │ 300-599 │     │ 600-899 │
└─────────┘     └─────────┘     └─────────┘
```

### Sharding Approach

| Approach | Pros | Cons | Selected |
|----------|------|------|----------|
| Hash-based | Even distribution | Hard to rebalance | No |
| Range-based | Easy to manage | Uneven distribution | No |
| Tenant-based | Flexible, isolation | Complex routing | **Yes** |

### Implementation Plan

| Phase | Scope | Timeline |
|-------|-------|----------|
| 1 | Sharding framework | Aug 2024 |
| 2 | Migrate 10 large tenants | Sep 2024 |
| 3 | Migrate remaining enterprise | Oct 2024 |
| 4 | Cross-shard query support | Nov 2024 |

### Dedicated Shards

Top tenants get dedicated shards:

| Tenant | Current Size | Shard |
|--------|--------------|-------|
| GlobalTech | 180GB | Dedicated |
| FinanceFirst | 120GB | Dedicated |
| TechCorp | 95GB | Dedicated |
| Others | Varied | Shared (by range) |

### Cross-Shard Queries

For admin and analytics:
- Materialized views for aggregations
- Read replicas in data warehouse
- Async data replication to BigQuery

### Discussion

**Kevin O'Brien:** "How do we handle tenant moves between shards?"

**Maria:** "Online migration tool with dual-write during transition. Target is <5 minute downtime window."

**Priya Patel:** "Impact on DevPipeline? We have cross-tenant analytics."

**Maria:** "Migrating analytics to BigQuery. DevPipeline reads from there for cross-tenant queries."

**Alex Wong:** "Security implications of shared shards?"

**Maria:** "Row-level security enforced at app layer. Audit logging on all queries. No change in security posture."

### Decision

**APPROVED** with conditions:
1. Complete POC with 2 large tenants before full rollout
2. Detailed migration runbook required
3. Performance benchmarks pre/post migration
4. Security review of cross-shard query paths

---

## 4. Tech Debt Review

**Presenter:** James Liu

### Current Tech Debt Inventory

| Category | Items | Severity | Effort |
|----------|-------|----------|--------|
| Legacy authentication | 3 | High | Large |
| Deprecated dependencies | 12 | Medium | Medium |
| Test coverage gaps | 8 | Medium | Medium |
| Documentation | 15 | Low | Small |
| Code quality | 20 | Low | Small |

### Priority Items

**1. Legacy Authentication Service**
- Still using OAuth 1.0 for some integrations
- Security risk
- Effort: 4 weeks
- **Priority: P1**

**2. Node.js 16 → 20 Upgrade**
- Node 16 EOL in September
- 15 services affected
- Effort: 3 weeks
- **Priority: P1**

**3. Deprecated AWS SDK v2**
- Migrate to SDK v3
- 8 services affected
- Effort: 2 weeks
- **Priority: P2**

**4. Test Coverage Improvements**
- Critical paths at 65% coverage
- Target: 85%
- Effort: Ongoing
- **Priority: P2**

### Q3 Tech Debt Budget

Allocating 20% of engineering capacity to tech debt:

| Month | Focus |
|-------|-------|
| August | Node.js upgrade |
| September | Legacy auth deprecation |
| October | AWS SDK migration |

### Discussion

**David Park:** "20% allocation is aggressive with AI launch. Can we do 15%?"

**James:** "Node.js upgrade is non-negotiable given EOL. Let's do 20% in August, 15% Sept-Oct."

**Decision:** 20% August, 15% Sept-Oct, reassess in November.

---

## Action Items

| Action | Owner | Due Date |
|--------|-------|----------|
| API Gateway security review | Alex Wong | Jul 25 |
| AI infrastructure detailed design | Ryan Chen | Jul 31 |
| Sharding POC with 2 tenants | Maria Santos | Aug 15 |
| Node.js upgrade plan | Platform team | Aug 1 |
| Legacy auth deprecation RFC | Kevin O'Brien | Aug 8 |

---

## Parking Lot

Items deferred to future meetings:
1. Kubernetes multi-cluster strategy
2. GraphQL federation review
3. Event sourcing evaluation
4. Edge computing POC

---

## Next Meeting

**Date:** August 15, 2024
**Topics:** Sharding POC results, AI infrastructure update

---

*Distribution: Engineering Leadership, Architecture Team*

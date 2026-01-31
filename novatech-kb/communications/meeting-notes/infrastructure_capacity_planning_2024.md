# Infrastructure Capacity Planning Review

**Meeting Type:** Capacity Planning
**Date:** July 19, 2024
**Time:** 2:00 PM - 3:30 PM CT
**Location:** Zoom
**Facilitator:** Kevin O'Brien, Staff Engineer

---

## Attendees

- Kevin O'Brien (Staff Engineer, Platform)
- David Park (VP Engineering)
- James Wilson (SRE Lead)
- Alex Thompson (Data Platform Lead)
- Jennifer Martinez (CFO)
- Finance Representative

---

## Purpose

Quarterly review of infrastructure capacity, utilization, and planning for H2 2024.

---

## Current State Overview

### Infrastructure Summary

| Component | Current | Utilization | Status |
|-----------|---------|-------------|--------|
| Compute (EC2/EKS) | 847 instances | 62% avg | 🟢 Healthy |
| Database (RDS/Aurora) | 45 instances | 71% avg | 🟡 Monitor |
| Cache (ElastiCache) | 28 nodes | 58% avg | 🟢 Healthy |
| Storage (S3/EBS) | 2.4 PB | 67% of quota | 🟢 Healthy |
| CDN (CloudFront) | 15 TB/day | 45% of quota | 🟢 Healthy |

### Cost Summary (Monthly)

| Category | Current | Budget | Variance |
|----------|---------|--------|----------|
| Compute | $285,000 | $300,000 | -5% |
| Database | $142,000 | $140,000 | +1% |
| Storage | $78,000 | $85,000 | -8% |
| Network | $45,000 | $50,000 | -10% |
| Other | $32,000 | $35,000 | -9% |
| **Total** | **$582,000** | **$610,000** | **-5%** |

---

## Growth Projections

### Customer Growth

| Metric | Current | Q3 Projection | Q4 Projection |
|--------|---------|---------------|---------------|
| Total customers | 2,847 | 3,100 | 3,400 |
| Enterprise customers | 127 | 145 | 165 |
| Monthly API calls | 4.2B | 5.0B | 6.2B |
| Data ingestion | 850 TB/mo | 1.1 PB/mo | 1.4 PB/mo |

### Capacity Requirements

Based on growth projections:

| Component | Current | Q3 Needed | Q4 Needed |
|-----------|---------|-----------|-----------|
| Compute | 847 | 980 | 1,150 |
| Database | 45 | 52 | 60 |
| Cache | 28 | 35 | 42 |
| Storage | 2.4 PB | 3.2 PB | 4.1 PB |

---

## Regional Capacity

### US-West (Primary)

| Resource | Capacity | Current | Headroom |
|----------|----------|---------|----------|
| EC2 | 1,500 | 520 | 65% |
| RDS | 80 | 28 | 65% |
| EKS nodes | 200 | 145 | 28% |

**Status:** 🟢 Sufficient capacity

### US-East

| Resource | Capacity | Current | Headroom |
|----------|----------|---------|----------|
| EC2 | 800 | 210 | 74% |
| RDS | 40 | 12 | 70% |
| EKS nodes | 100 | 68 | 32% |

**Status:** 🟢 Sufficient capacity

### EU-West (Dublin)

| Resource | Capacity | Current | Headroom |
|----------|----------|---------|----------|
| EC2 | 400 | 95 | 76% |
| RDS | 20 | 5 | 75% |
| EKS nodes | 50 | 32 | 36% |

**Status:** 🟢 Sufficient capacity, but growing

### AP-Southeast (Singapore)

| Resource | Capacity | Current | Headroom |
|----------|----------|---------|----------|
| EC2 | 100 | 22 | 78% |
| RDS | 5 | 0 | 100% |
| EKS nodes | 20 | 8 | 60% |

**Status:** 🟢 Early stage, minimal usage

---

## Bottleneck Analysis

### Identified Constraints

#### 1. Database Connection Pooling

**Issue:** PostgreSQL connection limits approaching threshold during peak
**Current:** 850 connections used of 1,000 limit
**Risk:** Service degradation if exceeded
**Mitigation:** Implement PgBouncer, increase RDS instance size

**Cost impact:** +$15,000/month for larger instances
**Timeline:** August deployment

#### 2. EKS Node Capacity in US-West

**Issue:** Only 28% headroom during peak hours
**Current:** 145 nodes, peaks at 182 (estimated)
**Risk:** Pod scheduling delays
**Mitigation:** Implement cluster autoscaler improvements

**Cost impact:** Existing budget (spot instances)
**Timeline:** Already in progress

#### 3. GPU Availability for AI Features

**Issue:** Limited GPU capacity in EU region
**Current:** 0 GPU instances in EU
**Need:** 8-12 GPU instances for AI feature launch
**Risk:** EU customers experience latency to US

**Cost impact:** +$40,000/month (p4d.24xlarge)
**Timeline:** Critical for October AI launch

---

## Cost Optimization Opportunities

### Reserved Instances

**Current coverage:** 45% of compute
**Recommended:** Increase to 70%
**Savings potential:** $45,000/month

| Instance Type | On-Demand | RI (1-year) | Savings |
|---------------|-----------|-------------|---------|
| m6i.xlarge | $0.192/hr | $0.121/hr | 37% |
| r6i.2xlarge | $0.504/hr | $0.318/hr | 37% |
| c6i.4xlarge | $0.680/hr | $0.429/hr | 37% |

**Recommendation:** Purchase 1-year reserved instances for stable workloads

### Spot Instances

**Current usage:** 15% of EKS compute
**Recommended:** Increase to 35%
**Savings potential:** $25,000/month

**Workloads suitable for spot:**
- CI/CD runners (DevPipeline)
- Batch processing jobs
- Development environments
- Non-critical background workers

### Storage Tiering

**Current:** 70% of S3 in Standard tier
**Recommended:** Implement lifecycle policies
**Savings potential:** $12,000/month

| Tier | Current | Recommended | Savings |
|------|---------|-------------|---------|
| Standard | 1.7 PB | 1.0 PB | - |
| Infrequent Access | 0.4 PB | 0.8 PB | 40% vs Standard |
| Glacier | 0.3 PB | 0.6 PB | 80% vs Standard |

---

## H2 2024 Capacity Plan

### Q3 2024 (July-September)

| Initiative | Cost Impact | Savings | Net |
|------------|-------------|---------|-----|
| Database scaling | +$15,000/mo | - | +$15,000 |
| Reserved instances | +$50,000 (upfront) | -$45,000/mo | -$30,000 |
| Spot instance expansion | - | -$25,000/mo | -$25,000 |
| Storage tiering | - | -$12,000/mo | -$12,000 |
| **Q3 Net Monthly** | | | **-$52,000** |

### Q4 2024 (October-December)

| Initiative | Cost Impact | Savings | Net |
|------------|-------------|---------|-----|
| AI infrastructure (GPU) | +$40,000/mo | - | +$40,000 |
| Multi-region expansion | +$20,000/mo | - | +$20,000 |
| Growth capacity | +$35,000/mo | - | +$35,000 |
| Continued optimizations | - | -$15,000/mo | -$15,000 |
| **Q4 Net Monthly** | | | **+$80,000** |

### Full Year Projection

| Quarter | Monthly Cost | vs Budget |
|---------|--------------|-----------|
| Q1 Actual | $565,000 | -7% |
| Q2 Actual | $582,000 | -5% |
| Q3 Projected | $558,000 | -9% |
| Q4 Projected | $662,000 | +4% |

---

## Key Decisions Required

### Decision 1: GPU Infrastructure for EU

**Context:** AI features launching Q4 require GPU compute in EU for latency
**Options:**
1. Deploy GPU instances in EU-West (+$40K/month)
2. Route EU AI traffic to US (increased latency)
3. Delay EU AI launch to 2025

**Recommendation:** Option 1 - Deploy EU GPUs
**Rationale:** Customer experience critical for AI feature success

**Decision:** Approved - Proceed with EU GPU deployment

---

### Decision 2: Reserved Instance Purchase

**Context:** Opportunity to save $45K/month with RI commitment
**Investment:** $50,000 upfront for 1-year terms
**Payback:** <2 months

**Decision:** Approved - Purchase recommended RIs

---

### Decision 3: Storage Lifecycle Policy

**Context:** 40% of S3 data not accessed in 90+ days
**Risk:** Retrieval times increase for archived data
**Savings:** $12K/month

**Decision:** Approved - Implement with 90-day transition policy

---

## Action Items

| Action | Owner | Due |
|--------|-------|-----|
| Purchase reserved instances | Kevin | Aug 1 |
| Implement PgBouncer | James | Aug 15 |
| Configure S3 lifecycle policies | Alex | Aug 10 |
| EU GPU instance setup | Kevin | Sep 15 |
| Spot instance expansion | James | Aug 30 |
| Update cost monitoring dashboards | Finance | Aug 5 |

---

## Monitoring and Alerts

### Key Metrics to Track

| Metric | Current | Alert Threshold |
|--------|---------|-----------------|
| CPU utilization (avg) | 62% | >80% |
| Memory utilization (avg) | 71% | >85% |
| Database connections | 850 | >900 |
| EKS node count | 145 | >170 |
| Storage growth rate | 8%/mo | >12%/mo |
| Monthly spend | $582K | >$650K |

### Capacity Review Schedule

- **Weekly:** Utilization metrics review
- **Monthly:** Cost variance analysis
- **Quarterly:** Full capacity planning (this meeting)

---

## Next Review

**Date:** October 17, 2024
**Focus:** Q3 actuals, Q4 final planning, 2025 preview

---

*Distribution: Engineering Leadership, Finance*
*Classification: Internal*

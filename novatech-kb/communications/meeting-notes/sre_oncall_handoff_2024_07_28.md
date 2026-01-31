# SRE On-Call Handoff

**Meeting Type:** On-Call Handoff
**Date:** July 28, 2024
**Time:** 9:00 AM - 9:30 AM CT
**Location:** Zoom
**Outgoing:** James Wilson
**Incoming:** Maria Santos

---

## Handoff Summary

### Week Overview (July 22-28)

| Metric | Value |
|--------|-------|
| Total pages | 7 |
| P1 incidents | 0 |
| P2 incidents | 1 |
| P3 incidents | 3 |
| Maintenance windows | 2 |
| False alarms | 3 |

### Availability

| Service | Target | Actual |
|---------|--------|--------|
| CloudForge | 99.9% | 99.98% |
| DevPipeline | 99.9% | 99.95% |
| SecureVault | 99.99% | 99.99% |
| DataLens | 99.9% | 99.97% |

---

## Active Issues

### Issue 1: Elevated Database Latency (US-East)

**Status:** Monitoring
**Started:** July 26, 2024 14:00 CT
**Severity:** P3

**Summary:**
PostgreSQL read latency elevated (p99: 45ms vs normal 20ms) in US-East region.

**Root Cause (Suspected):**
Large customer running heavy analytics queries during peak hours.

**Current Mitigation:**
- Added read replica capacity
- Customer notified, discussing query optimization

**Action Required:**
- Monitor during peak hours (2-4 PM CT)
- Escalate if p99 exceeds 100ms

**Runbook:** [Database Latency Response](link)

---

### Issue 2: Certificate Expiring (staging.cloudforge.novatech.com)

**Status:** Scheduled for renewal
**Expires:** August 5, 2024
**Severity:** P4

**Action Required:**
- Cert renewal PR submitted, needs merge
- Follow up if not merged by Aug 1

**PR Link:** [#4521](link)

---

## Recent Incidents

### INC-2024-0092: DevPipeline Build Queue Backup

**Date:** July 25, 2024
**Duration:** 35 minutes
**Severity:** P2
**Customers Affected:** ~200

**Summary:**
Build queue backed up due to runaway job consuming excessive resources.

**Resolution:**
Killed runaway job, queue cleared naturally.

**Follow-up:**
- Ticket created for job resource limits (ENG-4892)
- No customer complaints received

---

### INC-2024-0091: DataLens Ingestion Delay

**Date:** July 24, 2024
**Duration:** 15 minutes
**Severity:** P3
**Impact:** 5-minute data delay

**Summary:**
Kafka partition rebalancing caused temporary ingestion delay.

**Resolution:**
Self-resolved after rebalancing complete.

**Follow-up:**
- Investigating improved rebalancing settings
- No action needed this week

---

## Maintenance Completed

### July 24: Database Failover Testing (US-West)

- Duration: 30 minutes (window)
- Actual downtime: 8 seconds
- Result: Successful
- Customer notifications: Sent

### July 27: Kubernetes Node Patching

- Duration: 2 hours (rolling)
- Impact: None (rolling restarts)
- Result: All nodes patched

---

## Scheduled Maintenance (Upcoming)

### July 30: Database Minor Version Upgrade (US-East)

- **Window:** 2:00 - 4:00 AM CT
- **Expected Impact:** <30 seconds during failover
- **Customer Notification:** Sent July 25
- **Runbook:** [Database Upgrade](link)
- **Rollback Plan:** Documented

### August 1: Certificate Renewal (Production)

- **Window:** No downtime expected
- **Action:** Merge and deploy cert renewal

---

## Alerts to Watch

### High Priority

| Alert | Threshold | Notes |
|-------|-----------|-------|
| US-East DB latency | >100ms p99 | Currently elevated |
| Build queue depth | >500 | Had issue this week |
| Kafka consumer lag | >10000 | Monitor after rebalancing |

### Recent Flaky Alerts

| Alert | Flakiness | Action |
|-------|-----------|--------|
| `cdn-cache-hit-ratio` | 3 false positives | Threshold too aggressive, ticket ENG-4901 |
| `api-error-rate-ap` | 2 false positives | Spike from health checks, investigating |

---

## Key Contacts

### Escalation Path

| Level | Contact | When |
|-------|---------|------|
| L1 | Maria Santos (incoming) | First responder |
| L2 | Kevin O'Brien | Complex issues |
| L3 | David Park | Executive escalation |

### Team Availability

| Person | Status | Notes |
|--------|--------|-------|
| Kevin O'Brien | Available | Primary backup |
| Alex Thompson | OOO | Back Aug 1 |
| James Wilson | Available | Secondary backup |

---

## Tips for This Week

1. **Monday morning:** Check database latency early
2. **Tuesday night:** Database maintenance - be available 2-4 AM
3. **Thursday:** Certificate renewal should be complete
4. **General:** Build queue alerts are sensitive - check queue depth before paging

---

## Documentation Updates

- Updated runbook for [Database Failover](link) with new steps
- Added troubleshooting section to [Kafka Consumer Lag](link)

---

## Questions?

**James:** Available via Slack all week if you have questions. Good luck!

---

*Next handoff: August 4, 2024 9:00 AM CT*

# Incident Post-Mortem: CloudForge US-West Outage

**Incident ID:** INC-2024-0089
**Date of Incident:** July 20, 2024
**Post-Mortem Date:** July 23, 2024
**Severity:** P1 - Critical
**Author:** Kevin O'Brien, Staff Engineer

---

## Executive Summary

On July 20, 2024, CloudForge experienced a 47-minute partial outage in the US-West region affecting approximately 15% of customers. The root cause was a misconfigured database connection pool limit during a routine capacity upgrade. The issue was detected by automated monitoring and resolved by rolling back the configuration change.

---

## Timeline (All times in CT)

| Time | Event |
|------|-------|
| 02:15 | Capacity upgrade deployment begins in US-West |
| 02:18 | Configuration change applied to database tier |
| 02:23 | Error rate alerts begin firing |
| 02:25 | On-call engineer (Maria Santos) paged |
| 02:28 | Maria begins investigation |
| 02:35 | Database connection exhaustion identified |
| 02:42 | Decision to rollback configuration |
| 02:48 | Rollback initiated |
| 02:55 | Services recovering |
| 03:05 | Full recovery confirmed |
| 03:10 | Incident marked resolved |

**Total Duration:** 47 minutes
**Time to Detect:** 5 minutes
**Time to Resolve:** 42 minutes

---

## Impact

### Customer Impact

| Metric | Value |
|--------|-------|
| Customers affected | ~425 (15% of US-West) |
| Failed API requests | 23,450 |
| Failed deployments | 12 |
| Environments unavailable | 89 |

### Business Impact

| Category | Impact |
|----------|--------|
| SLA credits | ~$8,500 |
| Support tickets | 47 |
| Customer escalations | 3 |

### Affected Services

- CloudForge API (partial)
- Environment provisioning
- Deployment service
- Monitoring data collection

### Services NOT Affected

- Control plane
- Authentication
- Billing
- Other regions (US-East, EU-West)

---

## Root Cause Analysis

### What Happened

During a planned capacity upgrade, a database connection pool configuration was updated with an incorrect value. The change reduced the maximum connections from 500 to 50 (a typo in the configuration).

### Configuration Change

```yaml
# Intended change
database:
  connection_pool:
    max_connections: 500  # Increased from 400

# Actual change (typo)
database:
  connection_pool:
    max_connections: 50   # Missing a zero
```

### Why It Happened

1. **Manual configuration edit:** Change was made manually in production
2. **No validation:** Configuration validation didn't catch the drastic reduction
3. **Gradual impact:** Connections exhausted over ~5 minutes as load increased
4. **Night deployment:** Lower traffic delayed detection slightly

### Contributing Factors

1. Configuration management via manual YAML editing
2. Lack of automated bounds checking
3. Change review focused on structure, not values
4. Deployment during off-hours with reduced oversight

---

## Detection

### How We Detected

- **Primary:** Automated alerting on error rate (>1% for 2 minutes)
- **Secondary:** Customer-reported errors
- **Tertiary:** Database connection metrics

### Alert Timeline

| Time | Alert |
|------|-------|
| 02:23 | `cloudforge-api-error-rate` CRITICAL |
| 02:24 | `database-connection-pool-exhausted` WARNING |
| 02:25 | `pagerduty-oncall` triggered |

---

## Response

### Initial Response

1. On-call engineer acknowledged alert within 3 minutes
2. Initial hypothesis: Traffic spike
3. Checked dashboard, ruled out traffic increase

### Investigation

1. Identified database connection errors in logs
2. Checked database metrics - connections at limit
3. Reviewed recent changes in deployment log
4. Found configuration change 8 minutes before incident

### Resolution

1. Decision: Rollback configuration (fastest path)
2. Rollback initiated via deployment system
3. Connections gradually recovered
4. Monitored for 15 minutes post-recovery
5. Incident resolved

---

## What Went Well

1. **Fast detection:** Alerting caught issue within 5 minutes
2. **Clear escalation:** On-call response was immediate
3. **Good runbooks:** Database troubleshooting runbook was helpful
4. **Clean rollback:** Deployment system enabled quick rollback
5. **Communication:** Status page updated within 10 minutes

---

## What Went Poorly

1. **Root cause took too long:** 10 minutes to identify config change
2. **Manual configuration:** Typo shouldn't have been possible
3. **Validation gap:** Config change should have been caught
4. **Off-hours risk:** Deployment during low-traffic masked gradual degradation
5. **Change visibility:** Recent changes not immediately visible

---

## Action Items

### Immediate (Within 1 Week)

| Action | Owner | Due | Status |
|--------|-------|-----|--------|
| Add connection pool bounds validation | Maria | Jul 27 | Done |
| Update deployment checklist | Kevin | Jul 26 | Done |
| Customer communication for affected accounts | Amanda | Jul 24 | Done |

### Short-term (Within 1 Month)

| Action | Owner | Due | Status |
|--------|-------|-----|--------|
| Implement config-as-code with PR review | Platform Team | Aug 15 | In Progress |
| Add pre-deploy validation for critical configs | Maria | Aug 10 | Not Started |
| Create "recent changes" dashboard widget | James | Aug 5 | In Progress |
| Review all manual config processes | Kevin | Aug 20 | Not Started |

### Long-term (Within Quarter)

| Action | Owner | Due | Status |
|--------|-------|-----|--------|
| Full GitOps implementation for config | Platform Team | Q3 | Planning |
| Chaos engineering for connection exhaustion | SRE Team | Q3 | Not Started |
| Deployment time policy review | David | Q3 | Not Started |

---

## Lessons Learned

### Key Takeaways

1. **Automate validation:** Human error in config changes is inevitable
2. **Make changes visible:** Recent changes should be one click away
3. **Bounds checking:** Critical parameters need sanity checks
4. **Review rigor:** Even small changes need thorough review

### Process Improvements

1. All database configuration changes require peer review
2. Deployment checklist updated with config validation step
3. Off-hours deployments require additional approval

---

## Metrics

### Incident Response Metrics

| Metric | Target | Actual |
|--------|--------|--------|
| Time to detect | <10 min | 5 min ✓ |
| Time to acknowledge | <5 min | 3 min ✓ |
| Time to mitigate | <30 min | 42 min ✗ |
| Status page update | <15 min | 10 min ✓ |

### Service Level Impact

| SLA | Target | July MTD | This Incident Impact |
|-----|--------|----------|---------------------|
| Availability | 99.9% | 99.95% | -0.03% |
| API Latency (p99) | <500ms | 312ms | N/A |

---

## Communication Log

| Time | Channel | Message |
|------|---------|---------|
| 02:30 | #incident-response | Incident declared, investigation underway |
| 02:35 | Status page | "Investigating increased errors in US-West" |
| 02:50 | Status page | "Identified - Rolling back configuration" |
| 03:10 | Status page | "Resolved - Services fully recovered" |
| 03:15 | #incident-response | Incident resolved, post-mortem scheduled |
| Jul 21 | Email | Customer notification sent to affected accounts |

---

## Attendees (Post-Mortem Meeting)

- Kevin O'Brien (Facilitator)
- Maria Santos (On-call responder)
- James Wilson (Platform team)
- David Park (VP Engineering)
- Amanda Foster (Customer Success)

---

## Review Schedule

- **7-day review:** July 30, 2024 - Verify immediate actions complete
- **30-day review:** August 23, 2024 - Verify short-term actions complete

---

*Classification: Internal*
*Distribution: Engineering, SRE, Customer Success, Executive Team*

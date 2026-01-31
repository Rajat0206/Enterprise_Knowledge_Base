# On-Call Handoff - Week of July 21, 2024

**Meeting Type:** On-Call Handoff
**Date:** July 21, 2024
**Time:** 9:00 AM PT
**Outgoing:** Sarah Chen
**Incoming:** Mike Thompson

---

## Week Summary

### Incident Count

| Severity | Count | Resolved | Ongoing |
|----------|-------|----------|---------|
| P1 | 0 | 0 | 0 |
| P2 | 1 | 1 | 0 |
| P3 | 4 | 4 | 0 |
| P4 | 8 | 7 | 1 |

### On-Call Stats

- **Total pages:** 13
- **After-hours pages:** 3
- **False positives:** 2
- **Average response time:** 4 minutes

---

## Incident Details

### INC-2024-0715: Database Connection Exhaustion (P2)

**Time:** Monday 3:15 PM PT
**Duration:** 22 minutes
**Impact:** CloudForge API degraded for 15% of users

**Root Cause:** Connection pool leak in new deployment

**Resolution:**
- Rolled back deployment
- Connection pool fix deployed Tuesday

**Follow-up:**
- PR #4521 merged with fix
- Monitoring enhanced
- Post-mortem scheduled

---

### INC-2024-0717: High Memory Alert - Worker Nodes (P3)

**Time:** Wednesday 11:30 AM PT
**Duration:** 45 minutes
**Impact:** No customer impact (alert only)

**Root Cause:** Memory pressure from batch job overlap

**Resolution:**
- Staggered batch job schedules
- Increased memory limits temporarily

**Follow-up:**
- Batch job scheduling review scheduled
- Memory optimization ticket created

---

### INC-2024-0718: Certificate Expiry Warning (P3)

**Time:** Thursday 2:00 PM PT
**Impact:** No immediate impact (14-day warning)

**Resolution:**
- Renewed certificate
- Updated cert-manager automation

**Follow-up:**
- Audit all certificates
- Improve alerting lead time

---

### Ongoing: Flaky Alert - Disk Space Warning (P4)

**Status:** Being investigated
**Issue:** False positive alerts on /tmp partition
**Notes:** Threshold may be too aggressive

**Action for incoming:** Monitor and consider threshold adjustment

---

## System Health

### CloudForge

| Metric | Current | Threshold | Status |
|--------|---------|-----------|--------|
| Error rate | 0.02% | 1% | ✅ |
| P99 latency | 180ms | 500ms | ✅ |
| Success rate | 99.98% | 99.9% | ✅ |

### DevPipeline

| Metric | Current | Threshold | Status |
|--------|---------|-----------|--------|
| Build success rate | 94% | 90% | ✅ |
| Queue wait time | 45s | 120s | ✅ |
| Runner availability | 98% | 95% | ✅ |

### SecureVault

| Metric | Current | Threshold | Status |
|--------|---------|-----------|--------|
| Read latency | 5ms | 50ms | ✅ |
| Availability | 100% | 99.99% | ✅ |
| Auth success rate | 99.9% | 99% | ✅ |

### DataLens

| Metric | Current | Threshold | Status |
|--------|---------|-----------|--------|
| Query success rate | 99.5% | 99% | ✅ |
| Dashboard load time | 2.1s | 5s | ✅ |
| Alert delivery rate | 100% | 99% | ✅ |

---

## Upcoming Changes

### Scheduled Maintenance

**Saturday, July 27, 2:00-4:00 AM PT**
- Database version upgrade
- Expected downtime: 30 minutes
- Customer notification sent

### Deployments This Week

| Service | Date | Risk | Owner |
|---------|------|------|-------|
| CloudForge v3.2.2 | Monday | Low | Platform |
| DevPipeline runners | Tuesday | Medium | DevOps |
| DataLens v2.1 | Wednesday | Low | DataLens team |

### Known Issues

1. **Flaky test in CI** - Being addressed, may see false negatives
2. **Slow dashboard loading** - Optimization in progress
3. **Disk space alerts** - Adjust threshold if needed

---

## Runbook Updates

### New Runbooks

- `runbook-db-connection-exhaustion.md` - Added after Monday's incident
- `runbook-cert-renewal.md` - Updated with automation steps

### Runbooks to Review

- Kubernetes node drain procedure (outdated)
- Database failover (needs testing)

---

## Escalation Contacts

### Primary Escalation

| Area | Contact | Slack |
|------|---------|-------|
| Platform | Dev Sharma | @dev.sharma |
| Infrastructure | Tom Bradley | @tom.bradley |
| Security | Rachel Morrison | @rachel.morrison |
| Database | James Rodriguez | @james.r |

### Secondary Escalation

- Engineering Director: Marcus Chen (@marcus.chen)
- VP Engineering: Tom Bradley (@tom.bradley)

---

## Tips for This Week

1. **Watch the database metrics** closely - we just had connection issues
2. **Saturday maintenance** - Be available for rollback if needed
3. **DevPipeline deployment** - Medium risk, have rollback ready
4. **Disk alerts** - Likely false positives, verify before acting

---

## Questions from Incoming

**Q: What's the status of the connection pool fix?**
A: Deployed and verified. Monitoring shows healthy connections.

**Q: Should I adjust the disk alert threshold?**
A: Yes, if you see more false positives. Current threshold is 85%, consider 90%.

**Q: Who's the DBA contact for Saturday maintenance?**
A: James Rodriguez is primary. He'll be leading the maintenance.

---

## Handoff Confirmation

- [ ] Outgoing acknowledged handoff
- [ ] Incoming confirmed access and awareness
- [ ] PagerDuty schedule updated
- [ ] Slack status updated

---

*Handoff completed at 9:30 AM PT*

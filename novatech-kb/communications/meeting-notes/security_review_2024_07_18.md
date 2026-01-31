# Security Review Meeting - July 18, 2024

**Meeting Type:** Weekly Security Review
**Date:** July 18, 2024
**Time:** 11:00 AM PT
**Facilitator:** Rachel Morrison (CISO)
**Attendees:** Security Team, Engineering Leads, IT Security

---

## Agenda

1. Security incidents review
2. Vulnerability scan results
3. Penetration test findings
4. Compliance updates
5. Security roadmap items

---

## Security Incidents Review

### Last 7 Days

| Date | Severity | Type | Status |
|------|----------|------|--------|
| July 14 | Low | Phishing attempt | Resolved |
| July 15 | Medium | Suspicious login | Investigated |
| July 17 | Low | Policy violation | Resolved |

### Incident Details

**INC-2024-0714: Phishing Attempt**
- Target: 5 employees in Finance
- Detection: Email security gateway
- Action: Emails quarantined, users notified
- Lesson: Sender spoofed vendor domain

**INC-2024-0715: Suspicious Login**
- User: john.smith@novatech.com
- Activity: Login from unusual location (Thailand)
- Resolution: Confirmed legitimate - employee traveling
- Action: Reminder about travel notifications

**INC-2024-0717: Policy Violation**
- Issue: Employee shared credentials via Slack
- Action: Credentials rotated, coaching provided
- Follow-up: Security awareness reminder sent

---

## Vulnerability Scan Results

### Weekly Scan Summary

**Scan Date:** July 17, 2024
**Scope:** Production infrastructure

| Severity | Count | Change |
|----------|-------|--------|
| Critical | 0 | - |
| High | 2 | -1 |
| Medium | 8 | +2 |
| Low | 23 | -5 |

### High Severity Items

**VULN-4521: OpenSSL version outdated**
- Affected: 3 legacy servers
- Risk: Known CVE with CVSS 7.5
- Remediation: Patch scheduled for July 20
- Owner: DevOps team

**VULN-4523: TLS 1.0 enabled**
- Affected: Legacy API endpoint
- Risk: Deprecated protocol
- Remediation: Disable after customer notification
- Owner: Platform team
- Timeline: July 25

### New Medium Items

- 2 new findings related to missing security headers
- Assigned to frontend team for next sprint

---

## Penetration Test Findings

### Q2 External Pentest Results

**Vendor:** SecureAudit Inc.
**Scope:** External-facing applications
**Duration:** June 15-30, 2024

### Executive Summary

| Finding Type | Count |
|--------------|-------|
| Critical | 0 |
| High | 1 |
| Medium | 4 |
| Low | 7 |
| Informational | 12 |

### High Finding

**PT-2024-001: IDOR in API endpoint**
- Endpoint: /api/v2/reports/{id}
- Issue: Missing authorization check
- Impact: User could access other users' reports
- Status: **Fixed** (deployed July 5)
- Verification: Retested and confirmed fixed

### Medium Findings (Summary)

1. Session timeout too long (4 hours)
2. Missing rate limiting on login endpoint
3. Verbose error messages exposing stack traces
4. CORS policy overly permissive

**Remediation Status:** 2/4 complete, remaining in current sprint

---

## Compliance Updates

### SOC 2 Type II

- Audit period: Jan 1 - Dec 31, 2024
- External auditor: Deloitte
- Status: On track
- Next milestone: Q3 evidence collection (August)

### GDPR

- DPA updates completed for 3 vendors
- Data mapping refresh: 80% complete
- Privacy impact assessment: Scheduled for new SSO feature

### HIPAA

- BAA signed with healthcare customer (MedCorp)
- Healthcare environment isolated
- Compliance documentation updated

---

## Security Roadmap Items

### In Progress

| Item | Status | Target |
|------|--------|--------|
| Zero trust network | 40% | Q4 2024 |
| Hardware security keys | 60% | August 2024 |
| SIEM enhancement | 30% | Q4 2024 |
| Secret scanning in CI | 80% | July 2024 |

### Upcoming

1. **Security awareness training refresh** (August)
   - New phishing simulation campaign
   - Updated training modules

2. **Vendor security assessment automation** (Q3)
   - Self-service questionnaire portal
   - Risk scoring automation

3. **Privileged access management** (Q4)
   - Just-in-time access for production
   - Session recording for privileged accounts

---

## Action Items

| Item | Owner | Due |
|------|-------|-----|
| Patch OpenSSL servers | DevOps | July 20 |
| Disable TLS 1.0 | Platform | July 25 |
| Complete pentest remediations | Engineering | July 26 |
| Phishing simulation planning | Security | August 1 |
| SOC 2 evidence collection | Compliance | August 15 |

---

## Metrics

### Security KPIs

| Metric | Target | Current |
|--------|--------|---------|
| Mean time to patch (critical) | < 24 hrs | 18 hrs |
| Mean time to patch (high) | < 7 days | 5 days |
| Phishing click rate | < 5% | 3.2% |
| MFA adoption | 100% | 99.8% |
| Security training completion | 100% | 97% |

---

## Next Meeting

July 25, 2024 at 11:00 AM PT

---

*Notes taken by: Rachel Morrison*
*Distribution: Security Team, Engineering Leadership, Executive Team*
*Classification: Internal*

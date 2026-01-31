# Security Incident Post-Mortem Review

**Meeting Type:** Post-Incident Review
**Date:** July 15, 2024
**Time:** 2:00 PM - 3:30 PM CT
**Location:** Zoom (Confidential)
**Facilitator:** Robert Chen, CISO

---

## Attendees

- Robert Chen (CISO)
- James Wilson (Security Engineering Manager)
- Sarah Kim (Senior Security Engineer)
- David Park (Platform Engineering Lead)
- Michael Torres (DevOps Manager)
- Amanda Foster (VP Customer Success)
- Legal Representative

---

## Incident Summary

**Incident ID:** SEC-2024-0042
**Severity:** P2 (High)
**Status:** Resolved
**Customer Impact:** Minimal

### Timeline

| Time (CT) | Event |
|-----------|-------|
| Jul 12, 14:23 | Anomalous API activity detected by monitoring |
| Jul 12, 14:28 | Security team alerted via PagerDuty |
| Jul 12, 14:35 | Initial investigation started |
| Jul 12, 14:52 | Root cause identified - compromised API key |
| Jul 12, 15:05 | Affected API key revoked |
| Jul 12, 15:15 | Customer notified |
| Jul 12, 15:45 | All affected sessions terminated |
| Jul 12, 16:30 | Full remediation complete |
| Jul 12, 17:00 | Incident closed |

**Total Duration:** 2 hours 37 minutes
**Time to Detection:** 5 minutes
**Time to Containment:** 42 minutes
**Time to Resolution:** 2 hours 7 minutes

---

## Incident Details

### What Happened

On July 12, 2024, our security monitoring system detected unusual API activity patterns from a customer account. Investigation revealed that an API key belonging to customer "TechCorp Industries" had been compromised and was being used to make unauthorized API calls.

### Attack Vector

The API key was exposed in a public GitHub repository belonging to TechCorp. A third party discovered the exposed key and began making API calls to our platform.

### Data Accessed

- List of TechCorp's environments (names only)
- Environment configuration metadata
- No customer data was accessed
- No other customers were affected

### Actions Taken

1. Revoked compromised API key immediately
2. Terminated all active sessions for the key
3. Notified TechCorp security team
4. Reviewed audit logs for full scope
5. Confirmed no data exfiltration
6. Issued new API key to customer

---

## Root Cause Analysis

### Primary Cause

Customer accidentally committed API key to a public GitHub repository. The key was exposed for approximately 48 hours before being discovered by a third party.

### Contributing Factors

1. **No key rotation policy enforcement** - Customer had not rotated key in 8 months
2. **Insufficient key permissions** - Key had broader permissions than needed
3. **Delayed detection** - 48-hour exposure window before malicious use

### What Went Well

- Detection system identified anomalous activity within 5 minutes
- On-call engineer responded within 7 minutes
- Clear runbook for API key compromise
- Customer communication was swift and professional
- No customer data was accessed

### What Could Be Improved

1. Proactive scanning for exposed keys (GitHub, GitLab, etc.)
2. Automatic key rotation requirements
3. More granular API key permissions
4. Customer education on key security

---

## Impact Assessment

### Customer Impact

| Impact Area | Assessment |
|-------------|------------|
| Data breach | None - no customer data accessed |
| Service disruption | Minimal - 15 min during key rotation |
| Financial impact | None |
| Reputation | Low - customer appreciated response |

### Compliance Impact

- No PII accessed - GDPR not triggered
- No PHI accessed - HIPAA not triggered
- SOC 2 incident documented
- No regulatory notification required

---

## Remediation Actions

### Immediate (Completed)

| Action | Owner | Status |
|--------|-------|--------|
| Revoke compromised key | Security | ✅ Complete |
| Issue new key to customer | Security | ✅ Complete |
| Audit log review | Security | ✅ Complete |
| Customer notification | CS + Security | ✅ Complete |
| Incident documentation | Security | ✅ Complete |

### Short-Term (30 days)

| Action | Owner | Due Date | Status |
|--------|-------|----------|--------|
| Implement GitHub secret scanning | Security Eng | Aug 5 | In Progress |
| Add key rotation warnings | Platform | Aug 10 | Not Started |
| Update API key permissions model | Platform | Aug 15 | Not Started |
| Customer security best practices guide | CS | Aug 1 | In Progress |

### Long-Term (90 days)

| Action | Owner | Due Date | Status |
|--------|-------|----------|--------|
| Mandatory key rotation (90 days) | Platform | Sep 30 | Planning |
| Scoped API keys (per-service) | Platform | Oct 15 | Planning |
| API key health dashboard | Platform | Oct 30 | Planning |
| Security awareness campaign | CS + Marketing | Sep 15 | Planning |

---

## Technical Deep Dive

### Detection Mechanism

Our anomaly detection system flagged the following indicators:

1. **Geographic anomaly** - API calls from Eastern Europe (customer US-only)
2. **Rate anomaly** - 10x normal API call volume
3. **Pattern anomaly** - Enumeration-style API calls (list all resources)
4. **Time anomaly** - Activity outside customer's normal hours

### API Calls Made by Attacker

```
GET /api/v1/environments (12 calls)
GET /api/v1/environments/{id}/config (8 calls)
GET /api/v1/users (1 call - blocked by permissions)
GET /api/v1/secrets (1 call - blocked by permissions)
```

Total unauthorized calls: 22
Blocked calls: 2
Duration of unauthorized access: 27 minutes

### Permissions That Worked

The API key had `read:environments` scope, which limited the attacker's access. Attempts to access users and secrets were denied.

---

## Lessons Learned

### Security Team

1. Detection system performed as expected
2. Need proactive secret scanning
3. Consider IP allowlisting for API keys
4. Improve key permission granularity

### Engineering Team

1. API key permissions model needs refinement
2. Add key rotation enforcement
3. Implement key usage alerts for customers
4. Consider short-lived tokens

### Customer Success Team

1. Need better customer security education
2. Include API security in onboarding
3. Regular security check-ins with customers
4. Create self-service security audit tool

---

## Customer Communication

### Initial Notification (Jul 12, 15:15)

Sent to: TechCorp Security Team
Method: Phone call + Email

Content summary:
- Incident notification
- Immediate actions taken
- No data breach confirmed
- Request to rotate credentials

### Follow-up (Jul 12, 18:00)

Sent to: TechCorp CTO + Security
Method: Email

Content summary:
- Full incident report
- Scope of access
- Remediation complete
- Recommendations for customer

### Customer Response

TechCorp appreciated our rapid response and transparency. They have:
- Implemented their own secret scanning
- Rotated all NovaTech API keys
- Added to their security training

---

## Policy Updates

### API Key Policy Changes

1. **Rotation requirement:** API keys must be rotated every 90 days (enforcement starting Oct 1)
2. **Permission scoping:** New keys will require explicit scope selection
3. **Usage monitoring:** Customers will receive weekly usage summaries
4. **Anomaly alerts:** Optional customer-facing anomaly alerts

### Documentation Updates

- API security best practices guide (new)
- Key rotation documentation update
- Onboarding security checklist update

---

## Metrics & Monitoring

### New Monitoring Added

| Monitor | Threshold | Alert |
|---------|-----------|-------|
| Geographic anomaly | Non-allowed country | PagerDuty P2 |
| Rate spike | >5x baseline | PagerDuty P3 |
| Failed auth attempts | >10/min | PagerDuty P3 |
| After-hours activity | Customer defined | Email |

### Dashboard Updates

- Added API key health metrics
- Added geographic usage visualization
- Added rate anomaly trending

---

## Action Items

| Action | Owner | Due Date | Priority |
|--------|-------|----------|----------|
| GitHub secret scanning integration | Sarah Kim | Aug 5 | P1 |
| API key rotation enforcement | David Park | Sep 30 | P1 |
| Customer security guide | Amanda Foster | Aug 1 | P2 |
| Scoped API keys implementation | Platform Team | Oct 15 | P2 |
| Security awareness blog post | Marketing | Aug 15 | P3 |
| IP allowlisting feature | Platform Team | Nov 30 | P3 |

---

## Next Review

**Date:** August 15, 2024
**Purpose:** Review short-term action completion

---

*Classification: Internal - Confidential*
*Distribution: Security Team, Engineering Leadership, Legal*

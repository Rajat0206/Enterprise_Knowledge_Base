# UX Research Findings - July 2024

**Meeting Type:** Research Readout
**Date:** July 24, 2024
**Time:** 11:00 AM - 12:00 PM CT
**Location:** Zoom
**Presenter:** Sarah Kim, UX Researcher

---

## Attendees

- Sarah Kim (UX Researcher)
- Michelle Park (Design Lead)
- Emily Watson (VP Product)
- Jennifer Wu (PM, DataLens)
- Product and Design Teams

---

## Research Overview

### Studies Conducted

| Study | Method | Participants | Dates |
|-------|--------|--------------|-------|
| Dashboard V2 Concept Testing | Interviews | 12 customers | Jul 8-15 |
| DataLens NLQ Usability | Moderated testing | 8 users | Jul 15-19 |
| Mobile App Satisfaction | Survey | 156 responses | Jul 1-20 |
| Onboarding Friction | Analytics + Interviews | 1,200 signups + 6 interviews | Jul 1-20 |

---

## Study 1: Dashboard V2 Concept Testing

### Methodology

- 12 customers (mix of personas)
- 60-minute interviews
- Showed 3 design concepts
- Gathered preference and feedback

### Key Findings

#### Concept Preference

| Concept | Strong Prefer | Prefer | Neutral | Dislike |
|---------|---------------|--------|---------|---------|
| A: Widget Grid | 25% | 33% | 25% | 17% |
| B: Contextual Sections | 17% | 25% | 33% | 25% |
| C: Smart Dashboard | 58% | 25% | 8% | 8% |

**Winner:** Concept C (Smart Dashboard) with 83% positive response

#### What Users Loved About Concept C

1. **"Attention Needed" section** - 11/12 participants
   > "This is exactly what I want when I log in - what do I need to fix right now?"

2. **Personalized view** - 9/12 participants
   > "It shows me my projects, not everything in the company."

3. **AI insights** - 8/12 participants
   > "If it can actually tell me why my costs went up, that's huge."

#### Concerns About Concept C

1. **Predictability** - 6/12 participants worried about finding things
   > "What if I need to find something specific? Will it always be there?"

2. **Trust in AI** - 4/12 participants skeptical
   > "How do I know the AI is right? I'd want to verify."

3. **Customization** - 7/12 participants wanted some control
   > "Smart is great, but sometimes I know what I want to see."

### Recommendations

1. **Proceed with Concept C** as primary direction
2. **Add pinned widgets** for customization
3. **Include "Show your work"** for AI recommendations
4. **Provide fallback search** for specific items

---

## Study 2: DataLens NLQ Usability Testing

### Methodology

- 8 users (mix of technical and non-technical)
- Moderated usability testing
- 5 task scenarios
- Think-aloud protocol

### Task Success Rates

| Task | Success Rate | Avg Time | Difficulty |
|------|--------------|----------|------------|
| Basic query ("show errors") | 100% | 12 sec | Easy |
| Filtered query ("errors yesterday") | 87% | 28 sec | Easy |
| Comparative ("compare to last week") | 75% | 45 sec | Medium |
| Multi-step ("find the cause") | 50% | 2+ min | Hard |
| Complex ("anomalies in payment service") | 37% | 3+ min | Hard |

### Key Findings

#### What Worked

1. **Natural phrasing accepted** - Users liked flexibility
2. **Query suggestions helpful** - 6/8 used them
3. **Results visualization** - Clear and actionable

#### Friction Points

1. **Ambiguous queries** - System couldn't clarify
   > "I said 'show me problems' and it didn't know what kind"

2. **No query history** - Users wanted to refine
   > "I want to tweak my last query, not start over"

3. **Confidence unclear** - When was AI guessing?
   > "Is this the right answer or a best guess?"

4. **Complex queries failed** - Multi-step reasoning limited
   > "It got the first part right but didn't follow up"

### User Quotes

**Positive:**
> "This is so much easier than writing PromQL. I actually found what I was looking for."

**Needs improvement:**
> "It's great when it works, frustrating when it doesn't understand me."

### Recommendations

1. **Add clarification flow** for ambiguous queries
2. **Implement query history** with edit capability
3. **Show confidence scores** visibly
4. **Provide "Did you mean?"** suggestions
5. **Allow query refinement** ("show me more" / "filter by X")

---

## Study 3: Mobile App Satisfaction Survey

### Response Summary

- **Total responses:** 156
- **Response rate:** 24%
- **User segments:** Engineers (45%), DevOps (32%), Managers (23%)

### Overall Satisfaction

**Net Promoter Score (NPS): 32** (up from 28 last quarter)

| Rating | Percentage |
|--------|------------|
| Promoters (9-10) | 48% |
| Passives (7-8) | 36% |
| Detractors (0-6) | 16% |

### Feature Satisfaction

| Feature | Satisfaction (1-5) | Importance |
|---------|-------------------|------------|
| Alert notifications | 4.2 | Critical |
| Pipeline status | 4.0 | High |
| Quick actions | 3.4 | High |
| Dashboard viewing | 3.1 | Medium |
| Log viewing | 2.8 | High |

### Top Feature Requests

1. **Better log viewing** - 67 mentions
   > "Logs are unreadable on mobile. Need better formatting."

2. **Acknowledge alerts from app** - 45 mentions
   > "I can see alerts but have to open laptop to acknowledge."

3. **Widget for home screen** - 38 mentions
   > "iOS widget showing pipeline status would be great."

4. **Offline mode** - 22 mentions
   > "Doesn't work without connectivity. Need cached data."

### Recommendations

1. **Redesign log viewer** for mobile (larger text, better scroll)
2. **Add alert actions** (acknowledge, snooze, escalate)
3. **Build iOS/Android widgets** for key metrics
4. **Implement offline caching** for recent data

---

## Study 4: Onboarding Friction Analysis

### Funnel Analysis (n=1,200 signups)

| Stage | Count | Conversion | Drop-off |
|-------|-------|------------|----------|
| Started signup | 1,200 | 100% | - |
| Completed signup | 984 | 82% | 18% |
| Connected first repo | 621 | 52% | 30% |
| First successful build | 445 | 37% | 15% |
| Invited team member | 312 | 26% | 11% |
| Active after 7 days | 267 | 22% | 4% |

**Biggest drop-off:** After signup, before connecting repo (30%)

### Interview Findings

Conducted 6 interviews with users who dropped off:

#### Why Users Dropped Off

1. **Confused about first step** (4/6)
   > "I signed up but didn't know what to do next. There was no guide."

2. **Couldn't connect GitHub** (3/6)
   > "It asked for permissions I wasn't comfortable giving without understanding why."

3. **Too many options** (3/6)
   > "There were so many products. I just wanted to try CI/CD."

4. **Expected it to work automatically** (2/6)
   > "I thought it would detect my project and just work."

### Current vs. Desired Experience

**Current:**
Signup → Dashboard (blank) → "What now?"

**Desired:**
Signup → Guided setup → Quick win → Explore more

### Recommendations

1. **Add onboarding wizard** for first-time users
2. **Explain GitHub permissions** before requesting
3. **Single product focus** - let users pick one to start
4. **Template projects** - one-click working example
5. **Celebrate first success** - congratulations modal

---

## Cross-Study Insights

### Theme 1: Users Want Guidance, Not Just Tools

Across all studies, users expressed desire for:
- Clear next steps
- Recommendations
- Help understanding what's important

**Implication:** AI-assisted features resonate, but need to be trustworthy

### Theme 2: Mobile is for Monitoring, Not Action

Mobile users primarily want to:
- Check status quickly
- Get notified of problems
- Acknowledge/snooze alerts

**Implication:** Optimize mobile for glanceability, not full functionality

### Theme 3: Power Users Need Escape Hatches

Even when AI/smart features work well:
- Users want to override
- Users want to understand why
- Users want consistency option

**Implication:** Always provide manual alternative

---

## Action Items

| Action | Owner | Priority | Sprint |
|--------|-------|----------|--------|
| Dashboard V2 concept refinement | Michelle | P0 | Current |
| NLQ clarification flow design | Design | P0 | Current |
| Mobile log viewer redesign | Design | P1 | Next |
| Onboarding wizard spec | Product | P0 | Current |
| Mobile alert actions | Engineering | P1 | Next |
| NLQ confidence indicators | Engineering | P1 | Current |

---

## Next Research

### Planned Studies

| Study | Timeline | Method |
|-------|----------|--------|
| Dashboard V2 prototype testing | August | Usability testing |
| Onboarding wizard validation | August | A/B testing |
| Enterprise admin needs | September | Interviews |
| NLQ beta feedback | September | Survey + interviews |

---

## Questions?

Contact Sarah Kim: sarah.kim@novatech.com
Research repository: research.novatech.internal

---

*Distribution: Product, Design, Engineering*

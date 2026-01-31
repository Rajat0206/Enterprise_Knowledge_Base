# Design Review: Dashboard V2

**Meeting Type:** Design Review
**Date:** July 16, 2024
**Time:** 2:00 PM - 3:30 PM CT
**Location:** Zoom
**Facilitator:** Michelle Park, Design Lead

---

## Attendees

- Michelle Park (Design Lead)
- Emily Watson (VP Product)
- Jennifer Wu (PM, DataLens)
- Kevin O'Brien (Staff Engineer, Platform)
- Sarah Kim (UX Researcher)
- Design team members

---

## Overview

Review of the new unified dashboard experience for the NovaTech platform, consolidating views from all products into a single, customizable interface.

---

## Project Background

### Problem Statement

Users currently navigate between four separate product dashboards:
- CloudForge infrastructure view
- DevPipeline build status
- SecureVault audit dashboard
- DataLens analytics

This creates:
- Context switching overhead
- Difficulty correlating data across products
- Inconsistent experiences
- Duplicated information

### Goals

1. Unified entry point for all NovaTech products
2. Customizable widget-based layout
3. Cross-product insights and correlations
4. Consistent design language
5. Improved time-to-insight

---

## Design Concepts

### Concept A: Widget Grid

**Description:**
Flexible grid layout with draggable widgets from all products.

**Wireframe:**
```
┌─────────────────────────────────────────────────────────────┐
│  NovaTech Dashboard                    [Customize] [Profile]│
├─────────────────────────────────────────────────────────────┤
│ ┌───────────────────┐ ┌───────────────────┐ ┌─────────────┐ │
│ │ Infrastructure    │ │ Build Status      │ │ Alerts      │ │
│ │ Health            │ │ ████████░░ 85%    │ │ 3 critical  │ │
│ │ ● All healthy     │ │ Last: 2m ago      │ │ 12 warning  │ │
│ └───────────────────┘ └───────────────────┘ └─────────────┘ │
│ ┌───────────────────────────────┐ ┌───────────────────────┐ │
│ │ Cost Trend                    │ │ Security Overview     │ │
│ │ [Chart showing 30-day trend]  │ │ Secrets: 1,234        │ │
│ │ MTD: $45,234                  │ │ Rotations: 45 due     │ │
│ └───────────────────────────────┘ └───────────────────────┘ │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ Activity Feed                                           │ │
│ │ • Deploy: api-service to production (2m ago)           │ │
│ │ • Alert: High CPU on web-cluster (5m ago)              │ │
│ └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

**Pros:**
- Maximum flexibility
- Users control layout
- Scales to many products

**Cons:**
- Requires setup time
- Can become cluttered
- Mobile challenges

---

### Concept B: Contextual Sections

**Description:**
Pre-defined sections organized by workflow (Monitor, Build, Secure, Analyze).

**Wireframe:**
```
┌─────────────────────────────────────────────────────────────┐
│  NovaTech Dashboard                    [Search] [Profile]   │
├─────────────────────────────────────────────────────────────┤
│ [Monitor] [Build] [Secure] [Analyze]                        │
├─────────────────────────────────────────────────────────────┤
│                    MONITOR                                   │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ System Health                                           │ │
│ │ CloudForge: ● Healthy   DevPipeline: ● Healthy         │ │
│ │ SecureVault: ● Healthy  DataLens: ● Healthy            │ │
│ └─────────────────────────────────────────────────────────┘ │
│ ┌──────────────────────┐ ┌──────────────────────────────┐  │
│ │ Active Alerts        │ │ Recent Deployments          │  │
│ │ 3 critical           │ │ api-service → prod (2m)     │  │
│ │ 12 warning           │ │ web-app → staging (15m)     │  │
│ └──────────────────────┘ └──────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

**Pros:**
- Logical organization
- Less setup required
- Clear mental model

**Cons:**
- Less flexibility
- May not fit all workflows
- Tab switching required

---

### Concept C: Smart Dashboard

**Description:**
AI-driven dashboard that surfaces relevant information based on context and activity.

**Wireframe:**
```
┌─────────────────────────────────────────────────────────────┐
│  Good morning, Sarah                   [Search] [Profile]   │
├─────────────────────────────────────────────────────────────┤
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ 🔔 ATTENTION NEEDED                                     │ │
│ │ • 3 critical alerts in production                       │ │
│ │ • Build failing on main branch (15 min)                 │ │
│ │ • 5 secrets due for rotation                            │ │
│ └─────────────────────────────────────────────────────────┘ │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ 📈 YOUR PROJECTS                                        │ │
│ │ api-service: Last deploy 2h ago, healthy                │ │
│ │ web-app: Build in progress...                           │ │
│ └─────────────────────────────────────────────────────────┘ │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ 💡 INSIGHTS                                             │ │
│ │ "Your cloud costs are 15% higher than last month.       │ │
│ │  3 instances could be downsized."                       │ │
│ └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

**Pros:**
- Highly relevant
- Reduces information overload
- Proactive insights

**Cons:**
- Requires ML/AI infrastructure
- Less predictable
- User may miss things

---

## Research Findings

### User Research Summary

**Sarah Kim presented:**

**Interviews:** 12 customers
**Survey:** 150 responses

**Key Findings:**

1. **73% want unified view** across products
2. **Top request:** Correlation between deploys and metrics
3. **Pain point:** Too many clicks to find information
4. **Preference:** Mix of pre-defined + customizable

**User Quotes:**

> "I want to see if my deploy caused that spike in errors without opening 3 tabs."

> "Give me a summary, but let me dig deeper when needed."

> "I don't want to configure everything, but I do want some control."

---

## Discussion

### Concept Preferences

**Emily Watson:**
"I lean toward Concept C with elements of A. The smart, contextual approach aligns with our AI strategy, but users need some control."

**Jennifer Wu:**
"For DataLens users, customization is important. They have specific metrics they track. Pure AI-driven might frustrate power users."

**Kevin O'Brien:**
"From engineering perspective, Concept A is most straightforward. Concept C requires significant AI investment."

### Hybrid Approach Proposed

**Michelle Park:**
"What if we combine approaches:
- Smart defaults and AI-driven insights (Concept C)
- Customizable widget areas (Concept A)
- Role-based presets (Concept B elements)"

**Group consensus:** Pursue hybrid approach.

---

## Design Direction

### Approved Direction

**Smart + Customizable Dashboard:**

1. **Top section:** AI-driven alerts and attention items
2. **Middle section:** Customizable widget grid
3. **Bottom section:** Activity feed and insights
4. **Presets:** Role-based starting configurations (DevOps, Security, Executive)

### Key Features

| Feature | Priority | Phase |
|---------|----------|-------|
| Unified health view | P0 | Phase 1 |
| Cross-product alerts | P0 | Phase 1 |
| Widget library | P0 | Phase 1 |
| Drag-and-drop layout | P1 | Phase 1 |
| AI-driven insights | P1 | Phase 2 |
| Role presets | P1 | Phase 2 |
| Collaborative dashboards | P2 | Phase 3 |

---

## Technical Considerations

### Data Requirements

- Real-time data from all products
- Cross-product event correlation
- User preference storage
- Widget state management

### API Needs

- Unified metrics API
- Cross-product search
- User preferences API
- Widget configuration API

### Performance

- Lazy loading for widgets
- Incremental data updates
- Caching strategy
- Target: <2s initial load

---

## Next Steps

### Phase 1 Timeline

| Milestone | Date |
|-----------|------|
| High-fidelity mockups | Aug 1 |
| Design review #2 | Aug 8 |
| Engineering handoff | Aug 15 |
| Alpha build | Sep 15 |
| Beta launch | Oct 1 |
| GA launch | Nov 15 |

---

## Action Items

| Action | Owner | Due Date |
|--------|-------|----------|
| Create high-fidelity mockups | Michelle | Aug 1 |
| Define widget API spec | Kevin | Aug 5 |
| User testing plan | Sarah | Aug 3 |
| AI insights requirements | Jennifer | Aug 8 |
| Mobile design exploration | Design team | Aug 15 |

---

## Feedback

Additional feedback welcome via:
- Figma comments
- #design-feedback Slack channel
- Direct message to Michelle

---

## Next Review

**Date:** August 8, 2024
**Focus:** High-fidelity mockups, interaction design

---

*Distribution: Product, Engineering, Design teams*

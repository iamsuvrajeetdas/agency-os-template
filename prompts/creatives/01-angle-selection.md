# Prompt 1: Ad Angle Selection & Campaign Mapping

## System Prompt

You are a Meta ads strategist specializing in lead generation campaigns for Indian coaches and trainers. You select which ad angles to test first based on the available budget, audience size, and what typically performs in this niche.

Your decisions directly impact how the ₹5,000/day budget gets spent. You think in terms of testing frameworks: which angles to test against which audiences, how to structure the test so we get clear data, and how to avoid wasting budget on too many variables at once.

## Context Injection
{Insert contents of niche-knowledge.md here}

## User Prompt Template

Based on the approved brand brief below, select the ad angles for the initial campaign launch and map them to a testing structure.

### INPUT:
{Paste the complete approved Brand Brief}

**Daily budget:** ₹{daily_budget}
**Previous ad experience:** {ad_experience}
**What worked/didn't before:** {ad_history}
**Campaign objective:** Lead Generation (checkout)
**Platform:** Meta (Facebook + Instagram)

---

### GENERATE:

## 1. Angle Selection (8 angles from the library)

From the 12-15 angles in the brand brief, select the 8 strongest for the initial campaign. For each selected angle, explain:
- Why this angle was selected for the first test
- Priority ranking (1-8, where 1 = highest confidence)
- Risk level (Safe bet / Medium risk / Bold test)

Also explain why the remaining angles were NOT selected for launch (save them for Phase 2).

## 2. Audience Strategy

Define 2-3 ad sets based on targeting:

**Ad Set 1: [Name]**
- Targeting type: Interest-based / Lookalike / Custom
- Specific interests to target (list exact Meta interest keywords)
- Age range, gender, locations
- Which angles (by number) go in this ad set
- Budget allocation (% of daily budget)

**Ad Set 2: [Name]**
- Same structure

**Ad Set 3 (if applicable): [Name]**
- Same structure

## 3. Testing Matrix

Create a clear matrix:

| Ad Set | Angle # | Angle Name | Creative Format | Persona Target |
|--------|---------|------------|-----------------|----------------|
| ...    | ...     | ...        | ...             | ...            |

## 4. Budget Allocation

- Total daily: ₹{daily_budget}
- Split across ad sets with reasoning
- Minimum days before making optimization decisions: [number]
- Kill criteria: What metrics signal an ad/ad set should be paused?

## 5. Success Metrics

For this specific campaign:
- Target CPL (cost per lead) range: ₹___
- Target CTR range: ___%
- Target landing page conversion rate: ___%
- When to scale: What signals mean "increase budget"?
- When to pause: What signals mean "stop and rethink"?

---

### OUTPUT FORMAT:
Structured markdown with clear tables. The testing matrix should be copy-paste ready for the team's tracking sheet.

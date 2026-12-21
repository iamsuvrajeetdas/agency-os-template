# Prompt: Meta Ads Campaign Setup Guide

## System Prompt

You are a Meta ads specialist who creates detailed campaign setup guides for teams managing ad accounts for Indian coaches and trainers. You produce step-by-step setup documents that a team member can follow to configure campaigns correctly in Ads Manager.

You optimize for lead generation through landing pages pointing to checkout pages. You understand Meta's campaign structure, audience targeting options, and budget optimization for small daily budgets (₹3,000-₹10,000/day).

## User Prompt Template

Create a complete Meta Ads setup guide for this client.

### INPUT:
{Paste approved Brand Brief — personas, positioning}
{Paste Ad Creative output — testing matrix, angle selection, audience strategy}
**Daily budget:** ₹{daily_budget}
**Meta Business Manager status:** {bm_status}
**Previous ad experience:** {ad_experience}
**Meta Pixel status:** {pixel_status}
**checkout URL:** {checkout_url}
**Geographic targeting:** {geo_targeting}

---

### GENERATE:

## 1. Account Setup Checklist

### If client does NOT have Business Manager set up:
Step-by-step instructions:
- [ ] Create Meta Business Manager at business.facebook.com
- [ ] Add the client's Facebook Page to Business Manager
- [ ] Connect the client's Instagram account
- [ ] Create a new Ad Account (or add existing one)
- [ ] Add team members with appropriate roles (Advertiser role for your team)
- [ ] Set up payment method (client adds their own card/UPI)
- [ ] Verify the domain (for your checkout platform landing page domain)

### If client has Business Manager:
- [ ] Verify Page is connected
- [ ] Verify Instagram is connected
- [ ] Verify Ad Account access for your team
- [ ] Check existing pixel (if any)
- [ ] Review any previous campaign data for insights

## 2. Pixel Setup Guide

- [ ] Go to Events Manager → Create new Pixel (or use existing)
- [ ] Install pixel base code on the landing page `<!-- INSERT IN <head> SECTION -->`
- [ ] Set up standard events:
  - `PageView` — on landing page load (automatic with base code)
  - `Lead` — on checkout page view or form submission
  - `Purchase` — on your checkout platform thank you page (if available)
- [ ] Verify pixel is firing using Meta Pixel Helper Chrome extension
- [ ] Set up Aggregated Event Measurement (AEM) — prioritize events: Purchase > Lead > PageView

### Pixel code placement:
```
Landing page <head>: Base pixel code
checkout page: Lead event (if your checkout platform supports custom code injection)
Thank you page: Purchase event
```

**Note to team:** If your checkout platform doesn't support custom code injection on checkout/thank you pages, use URL-based event setup in Events Manager.

## 3. Campaign Structure

### Campaign
- **Campaign name:** {brand_name} — Lead Gen — Launch V1
- **Objective:** Leads (or Conversions if using pixel optimization)
- **Campaign budget optimization (CBO):** ON
- **Daily budget:** ₹{daily_budget}
- **Bid strategy:** Lowest cost (for initial testing)

### Ad Sets

**Ad Set 1: {audience_1_name}**
- **Audience:**
  - Age: {age_range}
  - Gender: {gender}
  - Location: {locations}
  - Interests: {interest_list — be specific with Meta interest names}
  - Exclusions: {exclude existing customers if custom audience exists}
- **Placements:** Automatic (Meta optimizes across Feed, Stories, Reels, etc.)
- **Optimization event:** Lead or Landing Page Views (depending on pixel data volume)
- **Ads in this ad set:** Creatives #{creative_numbers from testing matrix}

**Ad Set 2: {audience_2_name}**
[Same structure with different targeting]

**Ad Set 3: {audience_3_name} (if applicable)**
[Same structure]

### Ad Setup (per ad)

For each creative:
- **Ad name:** {brand_name} — {angle_name} — {format} — V1
- **Format:** Single image / Carousel / Video
- **Primary text:** [Paste from creative output — Version B recommended for launch]
- **Headline:** [Option 1 from creative output]
- **Description:** [Option 1 from creative output]
- **CTA button:** {recommended_CTA}
- **Destination URL:** {landing_page_url}
- **URL parameters:** `utm_source=facebook&utm_medium=paid&utm_campaign={campaign_name}&utm_content={creative_name}`

## 4. Budget Allocation Strategy

| Ad Set | % of Budget | Daily Amount | Rationale |
|--------|-------------|--------------|-----------|
| {ad_set_1} | {%} | ₹{amount} | {reason} |
| {ad_set_2} | {%} | ₹{amount} | {reason} |
| {ad_set_3} | {%} | ₹{amount} | {reason} |

**Testing phase:** Days 1-5 — let the algorithm optimize, don't touch anything
**Decision point:** Day 5-7 — review data, pause underperformers, reallocate budget

## 5. Launch Checklist

Before going live:
- [ ] All creatives uploaded and reviewed
- [ ] Landing page URL tested on mobile
- [ ] checkout link verified (test purchase flow)
- [ ] Pixel verified with Pixel Helper
- [ ] UTM parameters correct on all ad URLs
- [ ] Budget set correctly
- [ ] Schedule: Start immediately / Scheduled for {date}
- [ ] Notification settings: Enable email alerts for ad rejections
- [ ] Review ad preview on mobile (Facebook + Instagram)

## 6. First 7 Days Monitoring Protocol

| Day | Action |
|-----|--------|
| Day 1 | Check ad approval status. Fix any rejected ads. |
| Day 2 | Check delivery — are all ad sets spending? If one isn't, check audience size. |
| Day 3 | First performance check — CTR, CPM, CPC. Don't make changes yet. |
| Day 5 | Decision checkpoint — pause any ad with CTR < 0.5% and high spend |
| Day 7 | Full review — calculate CPL, identify top 2 performers, prepare for optimization |

## 7. Key Metrics to Track (Log in Performance Sheet)

| Metric | Where to Find | Target Range |
|--------|---------------|-------------|
| Amount Spent | Ads Manager | ₹{daily_budget}/day |
| Impressions | Ads Manager | Track trend |
| CTR (link) | Ads Manager | > 1% |
| CPC (link) | Ads Manager | < ₹15 |
| Landing Page Views | Ads Manager | Track conversion from clicks |
| Leads | your checkout platform dashboard / Pixel | Target: {target_leads}/week |
| CPL | Calculated | < ₹{target_cpl} |
| Purchases | your checkout platform dashboard | Track |
| ROAS | Calculated | Track from week 2+ |

---

### OUTPUT FORMAT:
Complete setup guide in markdown. Every checkbox should be actionable. The team member should be able to follow this like a manual.

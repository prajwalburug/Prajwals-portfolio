# Multi-Touch Attribution Model

## Approach: Position-Based (40/20/40)

A **position-based (U-shaped)** model that credits the first and last touch most heavily, with middle touches receiving shared credit:

| Touch Position | Credit % |
|----------------|----------|
| First touch (acquisition) | 40% |
| Last touch (conversion) | 40% |
| Middle touches (nurture) | 20% split equally |

This is the recommended starting point because it:
- Rewards both top-of-funnel marketing and bottom-of-funnel sales effort
- Prevents "last-click wins all" bias
- Avoids over-weighting middle touches that don't drive decisions

## Channel Taxonomy

```
Paid Search ────────────── Google Ads, Bing Ads
Paid Social ────────────── LinkedIn Ads, Meta Ads, TikTok
Organic Search ─────────── SEO, blog traffic
Organic Social ─────────── LinkedIn organic, Twitter/X
Email ──────────────────── Sequences, newsletters, nurture
Direct ─────────────────── Direct traffic, bookmarks
Referral ───────────────── Partner links, affiliate, word of mouth
Events ─────────────────── Webinars, conferences, meetups
Outbound ───────────────── Prospecting sequences
Partner ────────────────── Partner-sourced introductions
```

## Attribution Pipeline

```
┌─────────────────────────────────────────────┐
│ 1. Capture Raw Touchpoints                  │
│    - HubSpot forms (UTM params)             │
│    - Ad platforms (via tracking URLs)       │
│    - Email (HubSpot tracking)               │
│    - Outbound (logged at contact creation)  │
│    - Events (bulk import)                   │
└─────────────────┬───────────────────────────┘
                  │
┌─────────────────▼───────────────────────────┐
│ 2. Sessionize & Deduplicate                 │
│    - 30-min session window                  │
│    - Same source/medium within session = 1  │
│    - Ad clicks > organic within session     │
└─────────────────┬───────────────────────────┘
                  │
┌─────────────────▼───────────────────────────┐
│ 3. Map to Deal Path                         │
│    - All touches by deal contacts           │
│    - Lookback window: 90 days pre-first     │
│      touch to 7 days post-close             │
│    - Known deal = assign touches            │
│    - Unknown = attach at deal creation      │
└─────────────────┬───────────────────────────┘
                  │
┌─────────────────▼───────────────────────────┐
│ 4. Apply Attribution Model                  │
│    - Position-based by default              │
│    - First touch = earliest in path         │
│    - Last touch = deal creation event       │
│    - Middle = everything between            │
│    - Write credits to deal properties       │
└─────────────────┬───────────────────────────┘
                  │
┌─────────────────▼───────────────────────────┐
│ 5. Report                                    │
│    - Pipeline sourced by channel            │
│    - Revenue by first-touch source          │
│    - Campaign ROI (cost vs attributed rev)  │
│    - Time-to-close by source                │
└─────────────────────────────────────────────┘
```

## Property Mapping

When attribution runs, these deal properties are updated:

| Property | Value |
|----------|-------|
| `attribution_source_1` | "linkedin_ad_abm_q1" |
| `attribution_channel_1` | "paid_social" |
| `attribution_source_2` | "outbound_sequence" |
| `attribution_channel_2` | "outbound" |
| `attribution_first_touch_date` | 2026-03-15 |
| `attribution_last_touch_date` | 2026-06-10 |

## Campaign Structure

Campaigns in HubSpot are organized:

```
Parent: [Year] [Channel] [Theme]
  └─ Child: [Quarter] [Source] [Segment]

Example:
  2026 Paid Social ABM
  └─ Q3 LinkedIn Ads Series A
  └─ Q3 Meta Ads Fintech

  2026 Content Pipeline
  └─ Q3 GTM Playbook Download
  └─ Q3 Webinar - Revenue Architecture
```

UTM parameter convention:

| Parameter | Convention | Example |
|-----------|------------|---------|
| `utm_source` | Platform name | `linkedin`, `google`, `partner` |
| `utm_medium` | Traffic type | `cpc`, `social`, `email`, `referral` |
| `utm_campaign` | Campaign name | `abm_q1`, `content_playbook`, `webinar_jun` |
| `utm_content` | Creative variant | `hero_cta`, `demo_button`, `ebook_cover` |
| `utm_term` | Keyword (paid) | `gtm_ai_platform`, `revenue_os` |

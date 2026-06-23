# Object Model & Custom Properties

## Standard Objects With Custom Properties

### Contact

| Property | Type | Purpose |
|----------|------|---------|
| `inbound_lead_score` | Number (0-100) | AI-calculated lead quality score |
| `inbound_lead_source` | Single-line text | Specific source — "LinkedIn Ad - ABM Q1" vs "Google Search - Brand" |
| `inbound_contact_role` | Dropdown | `setter`, `closer`, `fulfillment`, `partner`, `buyer` |
| `routing_status` | Dropdown | `unassigned`, `assigned`, `accepted`, `rejected`, `recycled` |
| `routing_owner_type` | Dropdown | `setter`, `closer`, `fulfillment`, `nurture`, `partner` |
| `routing_reason` | Single-line text | Why this assignment was made (e.g. "ICP match >80, region EMEA") |
| `routed_at` | Date/time | When the last routing event occurred |
| `enrichment_company_size` | Number | Employee count (from enrichment) |
| `enrichment_funding` | Single-line text | Funding round + amount (from enrichment) |
| `enrichment_last_updated` | Date/time | When enrichment was last refreshed |
| `outbound_signal_type` | Dropdown | `tech_adoption`, `hiring`, `funding`, `leadership_change`, `content_mention` |
| `outbound_sequence_step` | Number | Current step in active sequence (0 = not sequenced) |
| `outbound_sequence_name` | Single-line text | Which sequence they're in |
| `nurture_enrolled` | Checkbox | Enrolled in nurture sequence |
| `nurture_last_action` | Date/time | Last nurture touchpoint |
| `nurture_cadence` | Dropdown | `weekly`, `biweekly`, `monthly`, `quarterly` |

### Deal

| Property | Type | Purpose |
|----------|------|---------|
| `deal_type` | Dropdown | `new_business`, `expansion`, `renewal`, `partner_sourced` |
| `deal_motion` | Dropdown | `inbound`, `outbound`, `partner`, `self_serve` |
| `setter_contact` | Single-line text | Who set the meeting (linked contact) |
| `closer_contact` | Single-line text | Who closed it |
| `meddic_score` | Number (0-10) | Composite MEDDIC score |
| `deal_risk_score` | Number (0-100) | Deal health risk (higher = riskier) |
| `deal_risk_flags` | Multi-checkbox | `stalled`, `no_champion`, `competition`, `budget_unknown`, `gone_cold` |
| `deal_next_action` | Single-line text | Recommended next action from AI |
| `deal_next_action_date` | Date | When the next action is due |
| `attribution_source_1` | Single-line text | Top source by attribution credit |
| `attribution_source_2` | Single-line text | Second source |
| `attribution_channel_1` | Single-line text | Channel for top source |
| `fulfillment_ticket_id` | Number | Associated fulfillment ticket (if won) |
| `forecast_category` | Dropdown | `commit`, `best_case`, `pipeline`, `upside` |

### Company

| Property | Type | Purpose |
|----------|------|---------|
| `company_tier` | Dropdown | `tier_1_icp`, `tier_2_near_icp`, `tier_3_expansion` |
| `company_icp_score` | Number (0-100) | ICP fit score from enrichment + firmographics |
| `company_revenue_range` | Dropdown | Revenue bracket (`<1M`, `1-5M`, `5-20M`, `20-50M`, `50M+`) |
| `company_employee_range` | Dropdown | Employee bracket |
| `company_tech_stack` | Multi-checkbox | Detected technologies |
| `company_funding_total` | Number | Total funding raised |
| `company_last_funding_date` | Date | Most recent funding date |
| `company_signal_count` | Number | Active outbound signals detected |
| `company_signal_last` | Date/time | Most recent signal timestamp |

## Custom Objects

### Routing Log

Records every routing decision for audit and optimization.

| Property | Type | Purpose |
|----------|------|---------|
| `routed_contact_id` | Number | Contact that was routed |
| `routed_company_id` | Number | Associated company |
| `assigned_to` | Number | HubSpot owner ID |
| `assigned_team` | Dropdown | `setter`, `closer`, `fulfillment`, `nurture` |
| `routing_rule` | Single-line text | Which rule triggered (e.g. "ICP >= 80 → setter") |
| `routing_score` | Number | Score at time of routing |
| `routing_status` | Dropdown | `success`, `rejected`, `recycled` |
| `routed_at` | Date/time | Timestamp |

### Signal Event

Records outbound signals for signal-based prospecting.

| Property | Type | Purpose |
|----------|------|---------|
| `signal_company_id` | Number | Company detected |
| `signal_type` | Dropdown | `tech_adoption`, `hiring`, `funding`, `leadership`, `content` |
| `signal_source` | Single-line text | Where detected (URL, tool name) |
| `signal_description` | Multi-line text | Raw signal description |
| `signal_confidence` | Number (0-100) | Confidence score |
| `signal_date` | Date | When signal was detected |
| `signal_acted_upon` | Checkbox | Whether a sequence was triggered |

### Attribution Touch

Stores individual touchpoints for multi-touch attribution.

| Property | Type | Purpose |
|----------|------|---------|
| `touch_contact_id` | Number | Contact who was touched |
| `touch_deal_id` | Number | Deal this touch influenced |
| `touch_campaign_id` | Number | Campaign this touch belongs to |
| `touch_type` | Dropdown | `form_fill`, `email_click`, `ad_click`, `organic_search`, `event`, `referral` |
| `touch_source` | Single-line text | Raw source (UTM source) |
| `touch_medium` | Single-line text | Raw medium (UTM medium) |
| `touch_channel` | Dropdown | `paid_search`, `paid_social`, `organic`, `email`, `direct`, `referral`, `event`, `outbound` |
| `touch_date` | Date/time | When the touch occurred |
| `touch_weight` | Number (0-100) | Attribution weight assigned by model |
| `touch_session` | Single-line text | Session ID for deduplication |

## Associations

| From | To | Type | Purpose |
|------|----|------|---------|
| Deal | Contact | Many-to-many | Deal contacts (buyer, champion, decision maker) |
| Deal | Company | Many-to-one | Account for the deal |
| Contact | Company | Many-to-one | Contact's account |
| Ticket | Deal | Many-to-one | Fulfillment items from a won deal |
| Ticket | Contact | Many-to-many | Who's working on fulfillment |
| Deal | Campaign | Many-to-one | Attribution — which campaign sourced the first touch |
| Contact | Campaign | Many-to-many | All campaigns a contact has touched |
| Deal | Product | Many-to-many | Line items on the deal |
| Signal Event | Company | Many-to-one | Signals detected for a company |
| Signal Event | Contact | Many-to-one | Contact who triggered the signal |
| Routing Log | Contact | Many-to-one | Contact's routing history |
| Attribution Touch | Deal | Many-to-one | All touches on a deal's path |
| Attribution Touch | Contact | Many-to-one | Contact's touches |

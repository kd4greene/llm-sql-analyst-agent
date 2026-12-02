# Potentially Dangerous Infrastructure Incidents: City Service Request Review

**Reporting period:** January 1–December 31, 2025  
**Data reviewed:** 2,000 service requests, 8 districts, and 100 event records

## Executive Summary

The 2025 request data show substantial district variation, with Eastbank receiving the largest raw volume (388 requests) and highest population-adjusted rate (431.1 per 100,000 residents). A transparent keyword screen of request descriptions flagged 331 records (16.6%) as potentially safety-related; this is a screening proxy, not confirmation of a dangerous condition. Road Maintenance had the largest flagged count (161), while Road Maintenance and General Inquiry together accounted for 219 of 331 flagged records. High priority was more common among keyword-flagged than unflagged requests (38.1% versus 17.7%), but 19 flagged records were unassigned and five remained open.

Requests averaged 0.892 per district-day when an event was active, compared with 0.614 on district-days without a recorded event. This association is not evidence that events caused the increase: event records include reporting and operational changes as well as weather and construction, and the analysis does not control for seasonality or overlapping events. Overall, the most actionable signal is the combination of elevated Eastbank volume and the large number of road-related potential-hazard reports; the city should validate those descriptions and inspect high-risk reports, especially unresolved or unassigned items.

## Scope and Method

The database contains 2,000 requests from 2025-01-01 through 2025-12-31, assigned across eight districts and nine intake categories. The district table provides population and road-mile denominators. The events table includes event dates, district, type, intensity, and description.

To identify *potentially hazardous* records, descriptions were screened case-insensitively for terms/phrases including `collapse/collapsed`, `fall`, `loose`, `swing`, `sharp`, `exposed`, `live wire`, `sparking`, `smoke`, `fire`, `gas leak`, `sinkhole`, `losing control`, `hole big enough`, and `broken open`. A record matching one or more terms is called **keyword-flagged** below. This deliberately simple rule supports triage and reproducibility; it does not establish whether the condition was genuinely dangerous or whether the wording referred to an active hazard.

District/event comparisons use 2025 calendar district-days (8 districts × 365 days). An event-active district-day is one where at least one event for that district spans that date. Requests are counted by their created date and district.

## Quantitative Results

1. **District concentration:** Eastbank led with **388 requests**, followed by Southpoint (**308**) and Old Port (**250**). Eastbank also had the highest rate at **431.1 requests per 100,000 residents** and **3.11 per road-mile**. Cedar Hills had the lowest raw count (**187**) and the lowest requests-per-road-mile rate (**1.31**).
2. **Potential hazard screening:** **331 / 2,000 requests (16.6%)** matched the description keyword screen. Of those, 126 were High priority (38.1%); among the 1,669 non-matching records, 296 were High priority (17.7%).
3. **Category concentration:** Road Maintenance produced **161 keyword-flagged requests** (25.5% of its 632 requests). General Inquiry had 58 flagged requests (21.2% of its 274). Together, these categories accounted for **219 / 331 (66.2%)** of the keyword-flagged records.
4. **Event association:** Across **744 event-active district-days**, there were 664 requests, or **0.892 per district-day**. Across **2,176 no-event district-days**, there were 1,336 requests, or **0.614 per district-day**—about **45% higher** on event-active days. Event types differed: Mobile Reporting Rollout days averaged 1.261 requests per district-day (309 requests over 245 district-days), Rainstorm days averaged 0.892 (58/65), and Construction days averaged 0.674 (31/46). These are descriptive overlaps, not causal effects.
5. **Monthly volume:** July was the highest-volume month (**193 requests**); February was the lowest (**135**). The number of requests rose from 136 in January to 187 in June, then varied from 193 in July to 156 in November.
6. **Recorded outcome:** Of the 331 keyword-flagged records, **289 were closed as Resolved**, **37 as Duplicate**, and **5 remained Open**. In the full request set, 1,810 were Closed/Resolved, 184 Closed/Duplicate, and 6 Open. “Resolved” is a recorded closure reason, not an independent inspection confirming safety.

## Classification Analysis: Category, Priority, and Outcome

The keyword screen is concentrated in Road Maintenance (161 flagged; 25.5% within-category) and General Inquiry (58; 21.2%). That General Inquiry has a substantial flagged count illustrates that an intake label alone is not a reliable safety classifier. Other category counts were Sanitation 33 (11.5%), Streetlight 25 (14.3%), Other 22 (17.5%), Tree Maintenance 13 (10.3%), Drainage 11 (6.2%), Traffic Signal 5 (8.5%), and Water Service 3 (2.1%). These counts reflect the text screen, not adjudicated incident severity.

Priority provides some useful triage signal: the High-priority share among keyword-flagged reports was **38.1%**, versus **17.7%** among reports without a matching term. However, **19 of 331 flagged reports (5.7%)** were Unassigned, so the proxy does not guarantee appropriate priority assignment. Five flagged reports were still Open; all other flagged records were closed. Of the flagged closed reports, 289 were marked Resolved and 37 Duplicate. A duplicate can be a valid repeat alert about a continuing hazard, so it should not automatically be treated as no risk without checking the linked/underlying work order.

The overall intake priorities were 1,443 Routine (72.2%), 422 High (21.1%), and 135 Unassigned (6.8%). (Percentages may not sum exactly due to rounding.)

## Events and Request Spikes

The all-event comparison indicates higher request volume on event-active district-days, but event types are heterogeneous. Rainstorms and construction overlap with 58 and 31 requests, respectively, across their active district-days, while Mobile Reporting Rollout overlaps with 309 requests across 245 district-days. The large rollout overlap is consistent with the possibility that reporting access changes affect recorded volume; the dataset alone cannot separate a real service-need increase from increased reporting. Some event types can also overlap on the same district-day, and the all-event/non-event comparison is not matched for time of year, intensity, or other factors.

The monthly series peaks in July, but without multiple years of observations and a controlled event study this cannot be attributed to any particular event or seasonal cause.

## Visualizations

![Requests by district](charts/requests_by_district.png)

![Monthly requests](charts/monthly_requests_2025.png)

![Keyword-flagged hazards by category](charts/hazard_proxy_by_category.png)

![Event vs. no-event request rate](charts/event_day_request_rate.png)

## Caveats and Limitations

- **Keyword classifications are uncertain.** The screen may miss hazards described with different wording and may flag benign, historical, secured, or already-remedied conditions. It is not a validated hazard detector or a count of confirmed dangerous incidents.
- **Population and infrastructure differ.** District population, road miles, and area are not interchangeable denominators. Per-capita counts do not control for commuter population, service usage, reporting propensity, infrastructure condition, or request channel. Per-road-mile rates are not risk-adjusted.
- **Request volume is not incident prevalence.** Duplicate submissions, reporting access, outreach, and channel choice can affect counts. A single condition may generate multiple requests, while unreported incidents are absent.
- **Outcome labels are administrative.** “Resolved” and “Duplicate” do not independently establish inspection, repair quality, or current safety. Six requests remain open citywide, including five keyword-flagged records.
- **Event analysis is descriptive.** Event windows are district/date overlaps. Event types can overlap; the event register includes operational and reporting changes as well as weather/construction. The one-year dataset does not establish causation, and the comparison is not adjusted for seasonality or district-level trends.
- **Limited period and context.** Only 2025 is represented; there are no reliable event-free matched controls, severity adjudications, asset identifiers, incident injury outcomes, or longitudinal recurrence measures in the analyzed fields.

## Recommendation

**Conduct a focused validation and field-triage review of keyword-flagged Road Maintenance reports in Eastbank.** Have a safety/engineering reviewer verify the original descriptions and current status, prioritize any still-open, unassigned, or duplicate-linked reports for confirmation, and record a standardized hazard type, asset/location, inspection result, and verified resolution. This directly tests the strongest observed category and district signals before changing citywide prioritization rules. A short pilot should measure the proportion confirmed as active hazards and time-to-inspection, then determine whether the screen or workflow should be expanded to other districts/categories.

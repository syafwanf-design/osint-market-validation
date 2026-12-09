# Adapting the method to other survey goals

FTTH market validation was the first use. The method itself is not tied to fibre. It is a way to turn a survey goal into a fixed set of agents, each collecting one kind of open evidence per location under written rules, with field data first and QA as a gate.

## Start from the survey goal

Before any agent runs, the survey owner and the analyst agree on four things:

1. **Decision**: what will be decided per location or area (build / don't build, open / don't open, visit / skip).
2. **Unit**: what a "point" and an "area" are (a street segment, a parcel, a shop, a village).
3. **Evidence**: which signals would change that decision, and which open sources can show them.
4. **Rules**: thresholds, scoring and the reason text a reviewer will read.

The agents are then chosen and configured to capture exactly that evidence, nothing more.

## What stays the same

| Building block | Role in any survey |
|---|---|
| Geo-spatial agent | Boundaries, points, probe spacing |
| Photo evidence agent | Recent, close, verifiable imagery per point; "no photo" when there is none |
| Context agents | Whatever the goal needs: land use, buildings, nearby places, wages, night lights |
| Competitor / market agent | Official sources first, social media as a labelled hint |
| Recommendation rule | One label and one reason per point |
| Area score | Weighted components agreed up front |
| QA gate | FAIL = 0 before human review |
| Field data first | Real survey answers are never overwritten |

## Examples of other goals

| Survey goal | Point / area | Evidence the agents would capture |
|---|---|---|
| Retail or branch site selection | Candidate plot / trade area | Footfall proxies (nearby places, roads), competitors, housing density, purchasing power |
| Tower or small-cell site pre-screening | Candidate location / cluster | Land use, building height and density, access roads, existing towers |
| Distribution and route planning | Outlet / route | Shop presence and type, opening signals, road access |
| Property or land due diligence | Parcel / block | Land use, flood or green-zone proximity, nearby facilities, recent imagery |
| Public-service or CSR targeting | Village / ward | Housing quality from imagery, facilities within reach, night lights |
| Pre-visit planning for field teams | Any point | What is already known, so the field visit only checks the gaps |

## Data availability and freshness

The method is only as good as the open data in the area.

- **Street-level imagery ages unevenly.** Dense city centres may have 2024-2025 panoramas, while small streets and rural areas may have nothing newer than several years, or nothing at all. That is why the photo agent has a hard age limit and says "no photo" instead of using old imagery.
- **A nearby-places agent fills much of the gap.** Listing what is around each point (restaurants, supermarkets, schools, clinics, workshops) gives context even where there is no recent photo. Place listings have their own freshness problem: closed businesses often stay listed, so recent reviews or photos are used as a sign that a place is still active.
- **Satellite views and building footprints** help judge housing density where imagery is missing, but need a per-area accuracy check.
- **Confidence is reported, not hidden.** Each area gets a confidence level based on how many points have recent, verified evidence, so a reviewer knows where a field visit is still needed.

## Caveat

Only the FTTH use has been run at scale (8,800 points). The examples above are design suggestions. Each new goal needs its own rule test on a sample, and its own check of how well open data matches the ground, before results are trusted.

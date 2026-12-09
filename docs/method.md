# Method: eight agents, one rulebook

Each "agent" is a step with one job, fixed inputs, fixed outputs and written rules. Some steps are automated scripts; some are AI-assisted with manual review. The point of splitting the work is auditability: every field in the final dossier can be traced to one agent and one rule.

| Agent | Job | Main inputs | Output per point / area |
|---|---|---|---|
| **1. Geo-spatial** | Area boundary, planned points, probe points | Boundary + points GeoJSON, list of planned homes per area | Clean boundary (multi-part areas split, slivers < 5% dropped), points, probe points spaced ≥ 35 m |
| **2. Street-level photo** | One verified photo per point, plus what is around it | Probe points, public street-level imagery, places | Photo, caption with capture date and camera distance, clickable link to the same panorama, occupancy class, nearby places |
| **3. Affordability** | Can a typical household afford a home-internet plan? | Local minimum wage (UMK) for the year | Affordability note; target plan price = 5-7% of local minimum wage, tax included |
| **4. Official ISP check** | Which competitors officially serve the city | ISP coverage pages that need **no** form or login, official news, field survey tags | One competitor label per ISP per area |
| **X. Social signals** | Local evidence of competitors and their prices | Public Facebook and TikTok posts, read-only, on a 20-30% sample of points per area | "Seen on social media" label, indicative competitor price range |
| **5. Compile + QA** | Build the interactive dossier and check it | Outputs of all agents | Single-file HTML dossier: satellite/OSM map, per-point panel, Take/Remove, Approve; QA report |
| **6. Night lights** | Development proxy | NASA GIBS VIIRS night-light imagery | Development index 0-10 |
| **7. Area score** | Score and grade per area | All of the above + per-point commercial scores | Score 0-100, grade A-D, decision note |

Plus one cross-cutting step:

| Step | Job |
|---|---|
| **Per-point recommendation** | `Recommended` / `Not recommended` for every point, from a location gate, a building-density check and a 0-100 commercial score. See [rules.md](rules.md). |

## Area score (Agent 7)

Five components add up to 100:

| Component | How |
|---|---|
| Geo & residential (25 pts) | 12.5 × share of recommended points + 12.5 × mean commercial score / 100 |
| Photo & data freshness | Share of points with verified, recent photo evidence |
| Socio-economic | Affordability vs. local wage, nearby businesses |
| ISP competition | Fewer active competitors = more points; a market with ≥ 5 active ISPs keeps a small base score |
| Night lights | Development index |

Grades: A and B = recommended, C = conditional (needs a macro check), D = not recommended. Agents 6 and 7 are recalculated every time a dossier is edited, so the score never drifts from the evidence.

## Why "field data first" matters

Real survey answers (occupancy, affordability, competitor seen at the door) beat any remote signal. The pipeline never overwrites them. It only adds a recommendation label and links, so the reviewer can always tell which points came from the field and which came from OSINT.

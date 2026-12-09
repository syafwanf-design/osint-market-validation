# Rules

The rulebook is versioned. When a rule changes, it is first tested on a sample, reported, approved, and only then applied to new batches. Finished dossiers are not silently rewritten.

## 1. Photo evidence (Agent 2)

Order of sources for each OSINT point:

1. **Street-level panorama**, only if the camera is **≤ 45 m** from the point **and** captured in **2024 or later**.
2. Otherwise, **one exterior photo of the nearest place ≤ 120 m** (building, street or surroundings). Food, interior and people photos are rejected. Candidates are reviewed manually in a numbered grid.
3. Otherwise **no photo**, stated plainly. The location is cached so it is not probed again within 25 m.

A photo is never copied from another point or area. Every point carries a clickable link to the exact panorama used, or to its own location if there is none.

Caption format:
`Point N — Street View Mon YYYY (camera ~X m from point) | Around ±40 m: <verified places>`

## 2. Per-point recommendation

Every point gets a label. "Unknown" is not allowed. Judged from a **sales** point of view, not a lenient one.

**A. Field-surveyed points**: not recommended if occupancy < 40% or not assessable, affordability "No", or no door-to-door access.

**B. Location gate** (OpenStreetMap land use), not recommended if:
- ≤ 35 m from a cemetery, school/campus, government office/police, hospital, sports field;
- ≤ 80 m from rice field, farmland, plantation, forest, swamp, scrub/vacant land, industry, mine, water.

**C. Very few houses**: not recommended if there are 0 buildings within 100 m in both building-footprint datasets and no surveyed point with ≥ 60% occupancy within 150 m. The footprint dataset must first be validated on a sample of about 24 points per city and is used only if ≥ 80% correct.

**D. Commercial score (0-100)**:

| Component | Points |
|---|---|
| Houses within 100 m | ≥ 30 → 40, 15-29 → 28, 8-14 → 15, < 8 → 4. If < 15, a satellite + photo check is mandatory and the visual class wins (dense 40 / medium 28 / sparse 4) |
| Businesses/facilities within 300 m | ≥ 20 → 25, 10-19 → 18, 5-9 → 10, < 5 → 3 |
| Photo evidence | Recent panorama ≤ 45 m → 15, one exterior place photo → 10, none → 3 |
| Competition | 20 − 3 × number of active ISPs (minimum 0) |

**Not recommended** if the score is **< 55** or the visual class is **sparse**. The reason is written in one short line, e.g. `Not recommended: cemetery (~20 m).`

## 3. Competitor labels (Agent 4 + Agent X)

| Label | Condition |
|---|---|
| present (survey) | ≥ 50% of field-surveyed points in the area name the ISP |
| present (social) | Agent X found a local post for the area's street or village, reviewed manually |
| possible | ISP officially serves the city, or local sellers are active on social media in the city |
| unclear | No evidence |
| absent | City not listed on the ISP's official coverage page |

Rules of evidence:
- Only sources that need **no** name, phone, email, OTP, login or order form.
- City-level coverage is **not** taken as proof for a specific street.
- SEO and affiliate sites are never enough on their own.
- Social-media prices are labelled *indicative* with month and year.
- Agent X is strictly read-only: no likes, follows, comments or messages. No personal data is stored.

## 4. QA (every batch)

1. Core QA script must report **FAIL = 0**.
2. Link QA: every point has a working panorama link and a coordinates link.
3. Content audit (target 100%): each area has full identity, boundary and a five-part score card; each point has specific occupancy, specific nearby places, affordability, competitor line, social sample, price line, 300 m business count, commercial score, a consistent label (`low potential ⇔ removed ⇔ has a reason`), photo or "no photo", and links.
4. Two or three dossiers rendered in a browser with no console errors.

## 5. Operations

- One batch of 20-30 areas at a time, reported before the next starts.
- Max 3-4 browser instances in parallel with ~1.5 s between requests (more crashed the workstation).
- Backup before editing; permanent checkpoints so a batch can resume.
- Temporary files cleaned after each batch passes QA.

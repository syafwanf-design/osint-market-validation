# Workflow

```mermaid
flowchart TD
  subgraph Intake
    A1[Boundary + points GeoJSON] --> A3
    A2[Planned homes per area] --> A3
    A3[Split field-surveyed vs. unsurveyed points<br/>apply exclude list] --> A4[Backup + base dossiers]
  end
  subgraph Context["City context (once per city)"]
    B1[OSM land use + building footprints] --> B2[Validate footprints<br/>on ~24 sample points]
    B3[Official ISP coverage<br/>no-form sources only]
    B4[Local minimum wage]
  end
  subgraph Batch["Per batch of 20-30 areas"]
    C1[Street-level photo ≤45 m, ≥2024] --> C2[Nearest place photo ≤120 m<br/>for points without panorama]
    C2 --> C3[Manual photo review grid]
    C3 --> C4[Businesses within 300 m<br/>satellite check for weak points]
    C4 --> C5[Recommendation per point]
    C5 --> C6[Agent X: social sample<br/>20-30% of points per area]
    C6 --> C7[Night lights + area score]
    C7 --> C8{QA FAIL = 0?}
    C8 -- no --> C1
    C8 -- yes --> C9[Summary workbook + report]
  end
  A4 --> C1
  B2 --> C4
  B3 --> C6
  B4 --> C7
  C9 --> D1[Macro check per area]
  D1 --> D2[Sales manager review<br/>Take/Remove per point, Approve per area]
  D2 --> D3[Escalation review]
  D3 --> D4[Final list of areas and homes<br/>ready to build]
```

## Hand-off format

- **One HTML file per area.** Self-contained (images embedded), opens offline. Satellite and OpenStreetMap basemaps, a panel per point with photo, caption, links, recommendation and evidence fields, Take/Remove buttons, and an Approve / Do-not-approve form for the area.
- **One summary workbook per city.** One row per area: score, grade, decision, confidence level (high ≥ 80% of points verified by field data or photo, medium 50-80%, low < 50%), counts of recommended and not-recommended points.

## Cadence

Batches are reported one at a time and the next one starts only on the owner's go-ahead. This kept the work reviewable and made it easy to stop a city early when priorities changed.

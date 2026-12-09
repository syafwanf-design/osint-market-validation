# OSINT Market Validation for FTTH Rollout

A rule-based, agent-assisted method to pre-screen residential areas before a fibre-to-the-home (FTTH) rollout, using open-source intelligence (OSINT) to fill the gaps left by door-to-door field surveys.

> **Portfolio note.** This repository documents the *method*, the *workflow* and *aggregate results* of work I designed and ran in 2026. It contains **no internal company data**: no site names or codes, coordinates, customer, surveyor or vendor data, credentials, or original dossiers. All examples are synthetic.

![Method overview](assets/method_overview.png)

## The problem

Before laying fibre in a neighbourhood, a planning team needs to know, street by street: are there enough houses, can people afford a home-internet plan, and who are the competitors? Field surveys answer this well but are slow and expensive, and many planned points are never visited. The result is often one verdict per area that is hard to audit later.

## The approach

1. **Field data first.** Points already surveyed on the ground are kept unchanged. OSINT only fills points the surveyors did not reach.
2. **Eight specialised agents** (Agent 1-7 + Agent X) collect evidence per point under fixed, written rules: street-level imagery near the point, satellite view, nearby places, building density, local wage level, official ISP coverage and public social-media signals.
3. **A recommendation per point** (`Recommended` / `Not recommended`) with a short, readable reason and a 0-100 commercial score.
4. **A score and grade per area** (0-100, A-D), rolled up into a summary workbook.
5. **Automated QA** must report `FAIL = 0` before any batch is handed over.
6. **Human review** closes the loop: a sales manager takes or removes each point in an interactive HTML dossier, then approves the area.

```mermaid
flowchart LR
  A[Area list, planned homes<br/>and boundary GeoJSON] --> B[Agent 1<br/>Geo-spatial]
  B --> C[Agent 2<br/>Street-level photo]
  C --> D[Agent 3<br/>Affordability]
  D --> E[Agent 4<br/>Official ISP check]
  E --> X[Agent X<br/>Social signals]
  X --> R[Per-point<br/>recommendation]
  R --> F[Agent 6 Night lights<br/>Agent 7 Area score]
  F --> G[Agent 5<br/>Compile dossier + QA]
  G -->|FAIL = 0| H[Human review:<br/>take/remove per point,<br/>approve per area]
  H --> I[Final list of areas<br/>ready to build]
  S[(Field survey data)] -. kept as is .-> G
```

## Beyond FTTH

The fibre rollout was the first use, but the method is goal-driven, not industry-specific. At the start of a survey the owner and analyst agree on the decision to be made, the unit of analysis, the evidence that would change that decision and the rules for judging it. The agents are then configured to capture exactly that evidence. The same building blocks (photo evidence, location context, competitor signals, per-point reasons, area score, QA gate, field data first) can support retail site selection, tower pre-screening, route planning, property due diligence or social-programme targeting. See [docs/adapting.md](docs/adapting.md). Only the FTTH use has been run at scale so far.

## Results (aggregate, as of December 2026)

| Metric | Value |
|---|---|
| Areas assessed | 600+ residential areas in 5 Indonesian cities/regencies (a 6th in progress) |
| Points assessed individually | 8,800 in total |
| Areas passing automated QA | 100% of delivered batches |
| Points with verified photo evidence | 77-95% in the four urban areas; about 18% in one rural regency with almost no street-level imagery |
| Points flagged "Not recommended" | roughly 4-11% per city, each with a written reason |

See [docs/results.md](docs/results.md) for lessons learned and known limits.

## Demo dossier (synthetic)

Each area is delivered as one self-contained HTML dossier: map, a panel per point with photo evidence and reasons, Take/Remove per point, and an Approve form per area. Two synthetic examples show the format; all names, numbers and maps are invented.

- [Example Area A](https://syafwanf-design.github.io/osint-market-validation/demo/demo-a.html): dense urban, grade A
- [Example Area B](https://syafwanf-design.github.io/osint-market-validation/demo/demo-b.html): semi-rural edge with farmland, grade C

Source files: [docs/demo/](docs/demo/).

![Demo dossier](assets/demo_dossier.png)

Rebuild them with `python3 examples/build_demo.py`. Only a handful of examples are published; the real dossiers stay internal.

## Repository contents

| Path | What it is |
|---|---|
| [docs/method.md](docs/method.md) | The eight agents, inputs and outputs |
| [docs/rules.md](docs/rules.md) | Photo, recommendation, competitor and QA rules |
| [docs/workflow.md](docs/workflow.md) | End-to-end flow from data intake to approved list |
| [docs/adapting.md](docs/adapting.md) | How to configure the agents for other survey goals |
| [docs/results.md](docs/results.md) | Aggregate results, lessons, limitations |
| [docs/data-handling.md](docs/data-handling.md) | What was kept private and why |
| [src/osint_mv/](src/osint_mv/) | Reference implementation of the scoring rules (pure Python, no scraping) |
| [examples/](examples/) | Synthetic data, a scoring script and the demo dossier generator |
| [docs/demo/](docs/demo/) | Two synthetic HTML dossiers |

## Try the reference scoring

```bash
python3 examples/run_example.py
python3 -m unittest discover -s tests
```

No dependencies beyond the Python 3.9+ standard library.

## What is deliberately not here

The production pipeline (browser capture, map scraping, dossier templates) is not published. It was built for an internal workflow, some sources have terms of use that do not allow redistribution of captured imagery, and the dossiers contain internal planning data.

## Skills shown

OSINT methodology, geospatial analysis (GeoJSON, OpenStreetMap land use, building footprints), market sizing and affordability, competitor intelligence, rule design and governance, agent orchestration, data QA, and translating field operations into a repeatable process.

## Author

Fitriyadi Syafwan, [LinkedIn](https://www.linkedin.com/in/fitriyadi-syafwan)

## License

Documentation: CC BY 4.0. Code in `src/`, `examples/` and `tests/`: MIT. See [LICENSE](LICENSE).

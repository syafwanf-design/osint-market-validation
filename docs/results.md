# Results and lessons

## Aggregate results (December 2026)

| | Value |
|---|---|
| Cities/regencies covered | 5 completed or mostly completed, 1 in progress |
| Areas (residential clusters) | 600+ |
| Points assessed one by one | 8,800 in total |
| Verified photo coverage | 77-95% in four urban areas; about 18% in one rural regency |
| Not recommended | roughly 4-11% of points per city, each with a one-line reason |
| QA | every delivered batch at FAIL = 0 |

Figures are rounded and aggregated on purpose. Per-area results stay internal.

## What worked

- **Written rules beat clever prompts.** Fixed thresholds (45 m, 2024, 120 m, score < 55) made results comparable across cities and easy to explain to reviewers.
- **One reason per rejected point.** Reviewers accepted "Not recommended: rice field (~60 m)" far faster than a bare score.
- **Field data first.** Never overwriting survey answers kept trust with the field team.
- **QA as a gate, not a report.** A batch was not delivered until FAIL = 0.

## What did not work, or needs care

- **Coverage is uneven.** Rural areas often have no recent street-level imagery. There the method falls back to place photos and satellite checks, and confidence drops. It is reported honestly as "no photo" rather than padded.
- **Building footprints are not ground truth.** Open building datasets matched reality roughly 60-85% of the time depending on the city, so they are validated per city and overruled by a visual check when counts are low.
- **Social media is a hint, not proof.** Posts are sparse, often city-wide, and prices are promotional. They are labelled indicative.
- **Official ISP coverage pages are coarse.** City-level listings do not prove a specific street is served.
- **Throughput is limited by the workstation**, not the method. Running too many browsers in parallel crashed the machine; 3-4 is the safe ceiling.
- **Rules changed during the project** (photo year, sales-view scoring, per-area social sampling). Versioning the rulebook and recording every change avoided mixing rule versions inside one city.

## What I would do next

- Measure precision against a held-out set of field-surveyed points per city, so the method has a real accuracy number instead of a coverage number.
- Replace manual photo review with a classifier, keeping a human spot check.
- Track cost and time per area against the field-survey baseline.

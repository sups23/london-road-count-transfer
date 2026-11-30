# Can a nearby road stand in for an uncounted road?

Does a nearby same-category road improve prediction of a held-out London count point’s 12-hour directional motor-vehicle count? How does the difference vary with distance to an eligible donor?

## Implementation milestones

1. **Acquire raw counts.** Use the [DfT download](https://roadtraffic.dft.gov.uk/downloads) and [API field guide](https://roadtraffic.dft.gov.uk/api-documentation). Pilot one London year and expand to 2017–2019. Select count point, date, direction, hour, category, coordinates and all motor vehicles. Credit DfT and retain Open Government Licence v3.0 attribution.
2. **Construct outcomes.** Require twelve distinct, valid hourly records from 07:00 to 19:00 for each site, date and direction. Audit duplicate rows, direction coding, missing locations and category changes. Test a zero count and an incomplete day. The target measures passages during a survey day.
3. **Hold out space.** Work in British National Grid metres. Start with a fixed-origin 2 km grid. Keep all years and directions of each site together and hold out entire blocks. Map blocks and test that no held-out site enters donor selection.
4. **Implement predictions.** Within each year and road category, summarize complete directional totals by donor site using the median so repeated surveys do not overweight a site. Compare the median of all eligible donor-site summaries with a distance-weighted median of the five nearest. Use all available when fewer than five exist. For zero distance use only co-located donors. Record unsupported targets separately.
5. **Measure transfer.** Score paired absolute errors on identical targets. Average within site, plot the paired difference by prespecified nearest-donor distance bins and label site counts. Report block-level variation and coverage. Map one example where a close road gives a poor estimate.
6. **Stress-test scale.** Shift the grid origin, increase block size and stratify by road category and year. If proximity helps only in well-sampled categories, qualify the finding. Document survey-day variation and uneven site selection before discussing unsurveyed roads.

**Suprav’s decisions.** Choose the spatial block size and donor rule before scoring. Implement the site exclusion check. Explain why a row split would allow information from a target site into training.
## Git workflow and definition of done

- Start with `git init -b main` in this project folder and commit this plan. The initial planning commit completes that step.
- Before analysis, commit a pinned Python setup, ignore rules for local environments and raw downloads, and a source manifest with retrieval date, release, checksum and reuse terms.
- Commit **each completed change**, including each feature implementation, fix, test, documentation edit and protocol revision. For each cohesive change, run the relevant check, review `git diff`, stage the intended paths with `git add`, inspect `git diff --cached`, then run `git commit -m "<specific description>"`. Use `git status --short` to check for leftovers. A milestone may require several feature commits. Record when and why a protocol changed relative to inspecting results.
- Implement `make reproduce` to validate pinned inputs and rebuild the main figure and its underlying results table. Document setup, data acquisition, measured runtime and storage. Verify from a clean checkout. Run lightweight fixture checks in CI.
- Open the README with the question, main figure and a plain-language finding. Include units, sample counts, baseline, exclusions, sensitivity analysis and limits. License original code separately and credit the data on published outputs.
- Maintain a short `CONTRIBUTIONS.md` with Suprav’s decisions, implementation and interpretation, substantial AI assistance and verification. Record AI assistance with this initial plan. Prepare application language after checking results. Suprav handles GitHub publication.

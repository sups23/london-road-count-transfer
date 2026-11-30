# Implementation tasks

Does a nearby same-category road improve prediction of a held-out London count point’s 12-hour directional motor-vehicle count? How does the difference vary with distance to an eligible donor?

## Execution and commits

This repository is already initialized on main. Work in task order. Check off a subtask only after verifying its output. Each cohesive implementation, fix or documentation change gets its own commit. Run its acceptance check, inspect git diff, stage named paths, inspect git diff --cached, run git diff --cached --check, commit with an imperative message and confirm git status --short. Include tests and the corresponding checklist update with the feature. Never stage raw downloads or private records. Keep commits local.

## 0. Establish a reproducible workspace

- [x] Record the interpreter and dependencies, ignore local data and caches, and document the first runnable command.
- [x] Start a provenance and contribution record. Distinguish provider checksums from local digests and synthetic inputs from observations. Record actual retrieval dates only after acquisition.
- [x] Verify the setup from the repository root. Suggested commit: `chore: establish research workspace`.

## 1. Acquire raw counts

Use the [DfT download](https://roadtraffic.dft.gov.uk/downloads) and [API field guide](https://roadtraffic.dft.gov.uk/api-documentation). Pilot one London year and expand to 2017–2019. Select count point, date, direction, hour, category, coordinates and all motor vehicles. Credit DfT and retain Open Government Licence v3.0 attribution.

- [x] Select the raw hourly survey product and preserve the provider field names in a schema mapping.
- [x] Verify the geographic filter and count dates on a single-year extract before expanding.
- [x] Review the output against the research question and record the command and outcome. Suggested commit subject: `acquire raw counts`.

## 2. Construct outcomes

Require twelve distinct, valid hourly records from 07:00 to 19:00 for each site, date and direction. Audit duplicate rows, direction coding, missing locations and category changes. Test a zero count and an incomplete day. The target measures passages during a survey day.

- [x] Group by site, date and direction and require the exact 12 hour-start labels 7 through 18.
- [x] Produce an exclusion ledger and a hand-calculated total including a valid zero.
- [x] Review the output against the research question and record the command and outcome. Suggested commit subject: `construct outcomes`.

## 3. Hold out space

Work in British National Grid metres. Start with a fixed-origin 2 km grid. Keep all years and directions of each site together and hold out entire blocks. Map blocks and test that no held-out site enters donor selection.

- [x] Assign a stable projected location per site; flag inconsistent coordinates before grid assignment.
- [x] Assert that train and test site IDs are disjoint across years and directions in each fold.
- [x] Review the output against the research question and record the command and outcome. Suggested commit subject: `hold out space`.

## 4. Implement predictions

Within each year and road category, summarize complete directional totals by donor site using the median so repeated surveys do not overweight a site. Compare the median of all eligible donor-site summaries with a distance-weighted median of the five nearest. Use all available when fewer than five exist. For zero distance use only co-located donors. Record unsupported targets separately.

- [x] Build site summaries only from training blocks and filter by year and category.
- [x] Test the zero-distance case, tied distances and no eligible donor; return actual donor counts.
- [x] Review the output against the research question and record the command and outcome. Suggested commit subject: `implement predictions`.

## 5. Measure transfer

Score paired absolute errors on identical targets. Average within site, plot the paired difference by prespecified nearest-donor distance bins and label site counts. Report block-level variation and coverage. Map one example where a close road gives a poor estimate.

- [x] Export paired errors with site, block and donor distance attached.
- [x] Plot site-weighted differences with counts per bin; report missing prediction coverage alongside errors.
- [x] Review the output against the research question and record the command and outcome. Suggested commit subject: `measure transfer`.

## 6. Stress-test scale

Shift the grid origin, increase block size and stratify by road category and year. If proximity helps only in well-sampled categories, qualify the finding. Document survey-day variation and uneven site selection before discussing unsurveyed roads.

- [x] Rerun the same frozen estimator with a shifted origin and wider blocks.
- [x] Compare by category and year and trace one geographically close failure back to its input survey records.
- [x] Review the output against the research question and record the command and outcome. Suggested commit subject: `stress-test scale`.

## 7. Reproduce and release

- [x] Configure CI fixture checks, run them locally, and run make reproduce from a clean checkout with pinned public inputs. Save the main figure, results table, runtime and input manifest.
- [x] Open the README with the question, empirical figure and finding. Include units, counts, exclusions and the strongest sensitivity check. Only claim results actually observed.
- [x] Update CONTRIBUTIONS.md with Suprav’s decisions and AI assistance; review attribution and code licensing before Suprav publishes. Commit the verified results and documentation.

## Pilot verification

On the pinned 2017 input, `python3 survey_days.py` produced 1,277 complete site-days and zero excluded groups. `python3 -m unittest -v` verified a true zero, a duplicate replacing a missing hour, and a combined direction. The completed study extends the same rules through 2019.

## Full-study verification

- Acquisition and outcomes: all three independently reacquired annual extracts matched their manifests. The survey ledger contained 4,965 complete directional totals and zero rejected groups.
- Spatial evaluation: `make test` passed eight fixtures, including cross-year site assignment, block exclusion, tied and absent donors, and equal site weighting. `outputs/sites.csv` identifies coordinate and category changes.
- Predictions and sensitivity: `make reproduce` rebuilt three grid designs, paired target errors, distance bands, year/category and block tables, plus the mapped failure case. The README reports the result and case IDs. Protocol choices are credited in CONTRIBUTIONS.md.
- Reproduction: a clean clone obtained all three annual extracts, ran the complete pipeline, and reproduced the tracked results byte-for-byte. The final run with the verified cache took 2 seconds. The workflow is configured and its eight tests passed locally. A hosted CI run awaits publication.

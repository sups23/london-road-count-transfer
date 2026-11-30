# Can a nearby road stand in for an uncounted London road?

![Extra absolute error from local donors, by distance to the nearest eligible donor](results/distance.png)

**The road-category median was the better default across 1,808 held-out count points.** Over 2017–2019 its site-weighted mean absolute error was 3,466 vehicles per 12-hour direction-day. The five-nearest-site estimator averaged 4,204, an additional 738 vehicles. Local estimates had higher average error even in the under-1 km band (+195 vehicles, 652 sites). There was no observed distance band where the local estimator first lost an advantage. The 5 km and above band included just 12 sites. [Figure data](results/subgroups.csv) · [Overall results](results/designs.csv)

## What a record measures

The UK Department for Transport provides hourly counts of vehicles passing a point on its survey day. We combined 59,580 hourly records into 4,965 complete 07:00–19:00 directional counts. All groups had twelve distinct hour starts, a cardinal direction, a recorded count and consistent metadata. Every target had an eligible donor. These are survey-day counts. Extending the result to annual traffic or to every unmeasured street would require evidence about temporal variability and how DfT selected its sites. [Input counts](results/input_counts.csv) · [Source and licence](PROVENANCE.md)

## A fair comparison for an unseen site

Hold out an entire 2 km grid square. Predict each direction-day in that square using same-year, same-category sites outside it. First summarize each donor site by its median directional count. The baseline takes the median across all eligible donor sites. The local method takes the inverse-distance weighted median of the five nearest (or all available when fewer exist). Both methods are direction-agnostic. Survey dates can differ between target and donors. Average errors within each target site before averaging across sites. This gives a repeatedly surveyed road the same weight as a road surveyed once. A site can contribute to more than one distance band. [Protocol frozen before scoring](PROTOCOL.md)

An ID keeps the same block across years. Twelve sites had more than one observed coordinate, so the analysis anchored each to the earliest eligible coordinate. Two sites changed road category and were matched using the target year's observed category. The full reproducible site audit is written to `outputs/sites.csv`.

## Sensitivity and error analysis

- Switching to 4 km blocks increased the local method’s excess error to 799 vehicles. Shifting the 2 km grid by 1 km in both directions gave 854. The local method won in 131 of 390 primary blocks, and category MB showed a small average gain of 21 vehicles on the primary grid. This variation limits a blanket rule about individual roads. The folded estimates share donor data, so block-to-block spread is descriptive. [Block summaries](results/blocks.csv) · [Year and category results](results/subgroups.csv)
- At count point 46654 on June 28, 2017, the southbound survey recorded 8,742 vehicles. The category estimate was 10,227 and the local estimate was 45,651. The nearest eligible site was only 720 metres away, yet the five donors had directional medians ranging from 11,282 to 58,734. This is the largest increase in absolute error among targets with a donor inside 1 km, selected by the published rule. The records identify the mismatch in volumes but cannot establish its cause. [Target record](results/case_target.csv) · [Donor survey dates and directions](results/case_donors.csv)

![Map of occupied primary folds and the target and donors for the selected failure](results/case_map.png)

## Reproduce

From a clean checkout, use CPython 3.11.2, GNU Make, venv and network access to PyPI and the DfT API. Run:

```sh
make reproduce
```

The command installs pinned plotting dependencies, runs eight fixture tests, fetches and verifies the three annual extracts, and rebuilds the tables and figures. The source CSVs use about 3.4 MB, the Python environment about 197 MB, and generated tables and figures about 1.2 MB. A clean clone reproduced the committed figures and tables byte-for-byte. With dependencies installed and all three verified files cached, the final run took 2 seconds. Initial API retrieval depends on network speed. For just the unit tests use `make test`. The CI workflow runs those tests on pushes and pull requests once this repository is published.

Inspect `outputs/primary_predictions.csv` for observed counts, pool and local predictions, nearest distance, donor IDs, and paired errors for every primary-design target. The portable summaries and figures are tracked in `results/`. [Implementation record](IMPLEMENTATION.md) · [Contributions](CONTRIBUTIONS.md)

Original code is licensed under MIT. Contains public sector information from the UK Department for Transport licensed under the Open Government Licence v3.0. The attribution applies to the tables and figures derived from the counts. [Code licence](LICENSE) · [Data provenance](PROVENANCE.md)

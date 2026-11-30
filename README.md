# Can a nearby road stand in for an uncounted London road?

We will compare category-wide and local estimates of the number of vehicles passing a survey point in one direction over 12 hours. Start with the 2017 London pilot. The spatial comparison is pending.

The initial pipeline uses Python 3.11.2 and its standard library. Run `python3 --version` to check the local interpreter. See [implementation tasks](IMPLEMENTATION.md) for the sequence and verification criteria.

## Acquire the pilot

Run `python3 fetch_pilot.py` from this directory. The downloader checks all pages, unique source IDs, London region 6, and 2017 survey dates. It sorts the selected fields by source ID and compares the CSV to the locally pinned digest in [the manifest](sources/london-2017.json) before replacing the local file. On a digest mismatch, inspect provider revisions before changing the manifest. The original pilot contained 15,324 hourly observations.

## Build survey-day totals

Run `python3 -m unittest -v` and then `python3 survey_days.py`. The latter reads the acquired CSV and writes a table of complete directional survey days and an exclusion ledger under `outputs/`. In the 2017 pilot, the 15,324 hourly rows formed 1,277 complete directional site-days with no excluded groups. These counts validate construction of the target. Evaluation on held-out roads is pending.

Contains public sector information from the UK Department for Transport licensed under the Open Government Licence v3.0. See [provenance](PROVENANCE.md).

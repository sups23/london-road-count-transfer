"""Reproduce the three spatial designs and the published study tables."""
import csv
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

from spatial import estimate, locations
from survey_days import summarize

RESULTS = Path("results")
OUTPUTS = Path("outputs")
DESIGNS = {"primary": (2000, 0), "shifted": (2000, 1000), "wide": (4000, 0)}
BANDS = ("0–1", "1–2", "2–5", "5+")


def distance_band(metres):
    return BANDS[sum(metres >= edge for edge in (1000, 2000, 5000))]


def table(path, rows, fields=None):
    path.parent.mkdir(exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields or list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def summarize_predictions(rows):
    by_site = defaultdict(list)
    for row in rows:
        if row["eligible"]:
            by_site[row["site"]].append(row)
    metrics = {}
    for key in ("pool_error", "local_error", "difference"):
        metrics[key] = (round(mean(mean(row[key] for row in group)
                                   for group in by_site.values()), 3) if by_site else None)
    return dict(targets=len(rows), scored=sum(map(len, by_site.values())),
                sites=len(by_site), blocks=len({r["block"] for r in rows}), **metrics)


def stratify(rows, field):
    groups = defaultdict(list)
    for row in rows:
        groups[row[field]].append(row)
    return [(key, summarize_predictions(group)) for key, group in sorted(groups.items())]


def main():
    days, excluded, inventory = [], [], []
    for year in (2017, 2018, 2019):
        with Path(f"data/london-{year}.csv").open(newline="") as source:
            raw = list(csv.DictReader(source))
        valid, invalid = summarize(raw)
        inventory.append(dict(year=year, hourly=len(raw), accepted=len(valid), excluded=len(invalid)))
        days.extend(valid)
        excluded.extend(invalid)
    table(RESULTS / "input_counts.csv", inventory)
    table(OUTPUTS / "all_exclusions.csv", excluded, ("count_point_id", "count_date", "direction_of_travel", "reason"))
    coords, moved = locations(days)
    categories = defaultdict(set)
    for day in days:
        categories[int(day["count_point_id"])].add(day["road_category"])
    table(OUTPUTS / "sites.csv", [dict(site=site, x=x, y=y, moved=int(site in moved),
                                       categories=" ".join(sorted(categories[site])))
                                  for site, (x, y) in sorted(coords.items())])
    print(f"{len(coords)} sites; {len(moved)} coordinate changes; "
          f"{sum(len(values)>1 for values in categories.values())} category changes")
    overall, strata, blocks = [], [], []
    for name, (width, shift) in DESIGNS.items():
        rows = estimate(days, width, shift)
        scored = [row for row in rows if row["eligible"]]
        for row in scored:
            row["distance_km_band"] = distance_band(row["nearest_m"])
        overall.append(dict(design=name, **summarize_predictions(rows)))
        for field in ("year", "category", "distance_km_band"):
            subset = scored if field == "distance_km_band" else rows
            for value, stats in stratify(subset, field):
                strata.append(dict(design=name, field=field, value=value, **stats))
        for key, stats in stratify(rows, "block"):
            blocks.append(dict(design=name, block=key, **stats))
        if name == "primary":
            fields = tuple(dict.fromkeys(field for row in rows for field in row))
            table(OUTPUTS / "primary_predictions.csv", rows, fields)
            close = [row for row in scored if row["nearest_m"] < 1000]
            case = max(close, key=lambda row: row["difference"]) if close else min(scored, key=lambda row: row["nearest_m"])
            donor_ids = set(map(int, case["donor_ids"].split()))
            relevant = defaultdict(list)
            for day in days:
                site = int(day["count_point_id"])
                if site in donor_ids and day["road_category"] == case["category"] and day["count_date"][:4] == case["year"]:
                    relevant[site].append(day)
            table(RESULTS / "case_target.csv", [case])
            table(RESULTS / "case_donors.csv", [
                dict(site=site, x=coords[site][0], y=coords[site][1],
                     median_volume=median(d["vehicles_12h"] for d in group),
                     survey_records=" ".join(d["count_date"] + "/" + d["direction_of_travel"] for d in group))
                for site, group in sorted(relevant.items())])
    table(RESULTS / "designs.csv", overall)
    table(RESULTS / "subgroups.csv", strata)
    table(RESULTS / "blocks.csv", blocks)


if __name__ == "__main__":
    main()

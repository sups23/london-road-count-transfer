"""Build complete directional survey-day totals from the London pilot."""
import csv
from collections import defaultdict
from pathlib import Path

from fetch_pilot import DESTINATION

KEY = ("count_point_id", "count_date", "direction_of_travel")
META = ("road_category", "easting", "northing")
HOURS = set(range(7, 19))


def summarize(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row[field] for field in KEY)].append(row)
    totals, exclusions = [], []
    for key, records in sorted(groups.items()):
        identity = dict(zip(KEY, key))
        hours = [int(row["hour"]) for row in records]
        reasons = []
        if key[2] not in {"N", "S", "E", "W"}:
            reasons.append("non-cardinal or combined direction")
        if set(hours) != HOURS:
            reasons.append("unexpected or missing hour")
        if len(hours) != len(set(hours)):
            reasons.append("duplicate hour")
        metadata = {tuple(row[field] for field in META) for row in records}
        if len(metadata) != 1 or not all(records[0][field] for field in META):
            reasons.append("inconsistent or missing location/category")
        counts = [row["all_motor_vehicles"] for row in records]
        if not all(str(count).isdecimal() for count in counts):
            reasons.append("missing or invalid motor count")
        if reasons:
            exclusions.append({**identity, "reason": " | ".join(reasons)})
        else:
            totals.append({**identity, **dict(zip(META, metadata.pop())),
                           "vehicles_12h": sum(map(int, counts))})
    return totals, exclusions


def main():
    with DESTINATION.open(newline="") as source:
        totals, exclusions = summarize(csv.DictReader(source))
    output = Path("outputs")
    output.mkdir(exist_ok=True)
    for name, columns, rows in [
        ("survey_days", (*KEY, *META, "vehicles_12h"), totals),
        ("exclusions", (*KEY, "reason"), exclusions),
    ]:
        with (output / f"{name}.csv").open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=columns)
            writer.writeheader()
            writer.writerows(rows)
    print(f"{len(totals)} complete directional site-days; {len(exclusions)} excluded groups")


if __name__ == "__main__":
    main()

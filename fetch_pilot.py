"""Fetch London survey extracts and verify their canonical CSV digests."""
import argparse
import csv
import hashlib
import json
from datetime import date
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import urlencode
from urllib.request import urlopen

API = "https://roadtraffic.dft.gov.uk/api/raw-counts"
FIELDS = ("id", "count_point_id", "region_id", "year", "count_date",
          "direction_of_travel", "hour", "all_motor_vehicles", "road_category",
          "easting", "northing")
DESTINATION = Path("data/london-2017.csv")


def fetch_rows(year=2017):
    rows = {}
    page = 1
    total = None
    while True:
        query = urlencode({"filter[region_id]": 6, "filter[year]": year,
                           "page[size]": 1000, "page[number]": page})
        with urlopen(f"{API}?{query}", timeout=60) as response:
            batch = json.load(response)
        if total is None:
            total = batch["total"]
        if batch["current_page"] != page or batch["total"] != total:
            raise ValueError("Page metadata changed during download")
        for row in batch["data"]:
            if row["region_id"] != 6 or row["year"] != year or date.fromisoformat(row["count_date"]).year != year:
                raise ValueError("Unexpected location or year in pilot extract")
            if row["id"] in rows:
                raise ValueError(f"Repeated source row ID {row['id']}")
            rows[row["id"]] = {field: row[field] for field in FIELDS}
        if page == batch["last_page"]:
            break
        page += 1
    if len(rows) != total or not rows:
        raise ValueError("Incomplete pilot extract")
    return rows


def acquire(year):
    destination = Path(f"data/london-{year}.csv")
    manifest = json.loads(Path(f"sources/london-{year}.json").read_text())
    if destination.exists() and hashlib.sha256(destination.read_bytes()).hexdigest() == manifest["sha256"]:
        print(f"Verified cached {destination}")
        return
    rows = fetch_rows(year)
    destination.parent.mkdir(exist_ok=True)
    with NamedTemporaryFile(mode="w", encoding="utf-8", newline="", dir=destination.parent,
                            delete=False) as handle:
        temp = Path(handle.name)
        writer = csv.DictWriter(handle, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows[key] for key in sorted(rows))
    try:
        digest = hashlib.sha256(temp.read_bytes()).hexdigest()
        if manifest["sha256"] != digest:
            raise ValueError(f"Source differs from pinned extract: {digest}")
        temp.replace(destination)
    finally:
        temp.unlink(missing_ok=True)
    print(f"Verified {len(rows)} hourly records, SHA-256 {digest}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("years", type=int, nargs="*", default=[2017])
    for year in parser.parse_args().years:
        acquire(year)

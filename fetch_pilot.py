"""Fetch the DfT London 2017 pilot and verify its canonical CSV digest."""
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
MANIFEST = Path("sources/london-2017.json")


def fetch_rows():
    rows = {}
    page = 1
    total = None
    while True:
        query = urlencode({"filter[region_id]": 6, "filter[year]": 2017,
                           "page[size]": 1000, "page[number]": page})
        with urlopen(f"{API}?{query}", timeout=60) as response:
            batch = json.load(response)
        if total is None:
            total = batch["total"]
        if batch["current_page"] != page or batch["total"] != total:
            raise ValueError("Page metadata changed during download")
        for row in batch["data"]:
            if row["region_id"] != 6 or row["year"] != 2017 or date.fromisoformat(row["count_date"]).year != 2017:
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


def main():
    rows = fetch_rows()
    DESTINATION.parent.mkdir(exist_ok=True)
    with NamedTemporaryFile(mode="w", encoding="utf-8", newline="", dir=DESTINATION.parent,
                            delete=False) as handle:
        temp = Path(handle.name)
        writer = csv.DictWriter(handle, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows[key] for key in sorted(rows))
    try:
        digest = hashlib.sha256(temp.read_bytes()).hexdigest()
        manifest = json.loads(MANIFEST.read_text())
        if manifest["sha256"] != digest:
            raise ValueError(f"Source differs from pinned extract: {digest}")
        temp.replace(DESTINATION)
    finally:
        temp.unlink(missing_ok=True)
    print(f"Verified {len(rows)} hourly records, SHA-256 {digest}")


if __name__ == "__main__":
    main()

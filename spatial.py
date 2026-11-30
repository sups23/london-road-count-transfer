"""Leave-one-block-out donor selection for the DfT directional survey study."""
from collections import defaultdict
from math import dist
from statistics import median


def locations(rows):
    """Assign a stable observed coordinate to each site, tracking relocations."""
    sites = defaultdict(list)
    for row in rows:
        site = int(row["count_point_id"])
        sites[site].append((row["count_date"], int(row["easting"]), int(row["northing"])))
    coords = {site: min(obs)[1:] for site, obs in sites.items()}
    moved = {site for site, obs in sites.items() if len({r[1:] for r in obs}) > 1}
    return coords, moved


def block(coord, width, shift):
    return tuple((value - shift) // width for value in coord)


def local_prediction(nearest):
    colocated = [volume for distance, site, volume in nearest if distance == 0]
    if colocated:
        return median(colocated)
    values = sorted((volume, 1 / distance) for distance, site, volume in nearest)
    halfway = sum(weight for value, weight in values) / 2
    so_far = 0
    for value, weight in values:
        so_far += weight
        if so_far >= halfway:
            return value


def estimate(rows, width, shift):
    coords, moved = locations(rows)
    blocks = {site: block(coord, width, shift) for site, coord in coords.items()}
    observed = defaultdict(lambda: defaultdict(list))
    for row in rows:
        key = row["count_date"][:4], row["road_category"]
        observed[key][int(row["count_point_id"])].append(int(row["vehicles_12h"]))
    predictions = {}
    for key, sites in observed.items():
        medians = {site: median(values) for site, values in sites.items()}
        for target in sites:
            candidates = sorted((dist(coords[target], coords[site]), site, value)
                                for site, value in medians.items() if blocks[site] != blocks[target])
            x, y = blocks[target]
            entry = dict(block=f"{x}/{y}", eligible=len(candidates), donor_ids="",
                         nearest_m=None, pool=None, local=None)
            if candidates:
                nearest = candidates[:5]
                entry.update(nearest_m=nearest[0][0],
                             pool=median(volume for _, _, volume in candidates),
                             local=local_prediction(nearest),
                             donor_ids=" ".join(str(site) for _, site, _ in nearest))
            predictions[key, target] = entry
    result = []
    for row in rows:
        site = int(row["count_point_id"])
        year = row["count_date"][:4]
        pred = predictions[(year, row["road_category"]), site]
        observed_count = int(row["vehicles_12h"])
        entry = dict(site=site, year=year, date=row["count_date"], direction=row["direction_of_travel"],
                     category=row["road_category"], observed=observed_count, **pred)
        if pred["eligible"]:
            entry["pool_error"] = abs(pred["pool"] - observed_count)
            entry["local_error"] = abs(pred["local"] - observed_count)
            entry["difference"] = entry["local_error"] - entry["pool_error"]
        result.append(entry)
    return result

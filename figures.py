"""Render the empirical distance comparison, fold map and failure case."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from evaluate import BANDS, RESULTS
from spatial import block


CREDIT = "Source: UK Department for Transport, London raw counts 2017–2019. Open Government Licence v3.0."


def read(path):
    with path.open(newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source))


def make_distance_figure():
    records = read(RESULTS / "subgroups.csv")
    groups = {r["value"]: r for r in records if r["design"] == "primary" and r["field"] == "distance_km_band"}
    fig, ax = plt.subplots(figsize=(8, 4.7), layout="constrained")
    values = [float(groups[band]["difference"]) for band in BANDS]
    bars = ax.barh(BANDS, values, color="#226d72", height=.62)
    ax.bar_label(bars, labels=[f"+{v:,.0f}   ({groups[b]['sites']} sites)" for v,b in zip(values,BANDS)],
                 padding=5, fontsize=10)
    ax.set_xlim(0, max(values)*1.35)
    ax.invert_yaxis()
    ax.set_ylabel("Nearest eligible donor (km)")
    ax.set_xlabel("Additional absolute error from local donors (vehicles per 12 hours)")
    ax.set_title("Local donors had higher average error in every distance band", loc="left", pad=13)
    ax.spines[["right","top"]].set_visible(False)
    fig.supxlabel(CREDIT, fontsize=8, color="#505b60")
    fig.savefig(RESULTS / "distance.png", dpi=160)
    plt.close(fig)


def make_maps():
    sites = {int(r["site"]): (int(r["x"]),int(r["y"])) for r in read(Path("outputs/sites.csv"))}
    case = read(RESULTS / "case_target.csv")[0]
    target = sites[int(case["site"])]
    donors = read(RESULTS / "case_donors.csv")
    fig, axes = plt.subplots(1,2,figsize=(10,5), layout="constrained")
    all_sites, detail = axes
    for x,y in {block(c,2000,0) for c in sites.values()}:
        all_sites.add_patch(Rectangle((2*x,2*y),2,2,facecolor="#f2f5f5",edgecolor="#c3cecd",lw=.4))
    all_sites.scatter([x/1000 for x,y in sites.values()], [y/1000 for x,y in sites.values()],
                      s=2, color="#327078")
    all_sites.scatter(target[0]/1000,target[1]/1000,marker="*",s=80,color="#b94e24")
    all_sites.set_title("Survey sites and held-out 2 km squares")
    for donor in donors:
        x,y = sites[int(donor["site"])]
        detail.scatter(x/1000,y/1000,color="#327078")
        detail.annotate(donor["site"], (x/1000,y/1000), xytext=(3,5),textcoords="offset points",fontsize=8)
    bx,by=block(target,2000,0)
    detail.add_patch(Rectangle((2*bx,2*by),2,2,facecolor="#eaf1f4",edgecolor="#597d8a",zorder=0))
    detail.scatter(target[0]/1000,target[1]/1000,marker="*",s=120,color="#b94e24",label=f"Target {case['site']}")
    detail.legend(loc="upper left",fontsize=9)
    detail.set_title("Largest local loss with a donor <1 km away")
    for ax in axes:
        ax.set_aspect("equal",adjustable="datalim")
        ax.set_xlabel("British National Grid easting (km)")
        ax.set_ylabel("Northing (km)")
    fig.supxlabel(CREDIT, fontsize=8, color="#505b60")
    fig.savefig(RESULTS / "case_map.png",dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    make_distance_figure()
    make_maps()

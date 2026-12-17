# Draws docs/coverage-map.png and rewrites the "At a glance" block of README.md from the tables in data/,
# so the map and the numbers always match the data.
# Run from the project root:
#   python3 script/readme-summary.py
# The map is in the Equal Earth projection (EPSG:8857), computed here from its published formula.
# Country outlines are Natural Earth 1:50m (public domain), kept in raw/ after the first run.
# Colours are Okabe-Ito, safe for colour-blind readers, and every system also has its own marker shape.
import json
import re
import urllib.request
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.collections import PolyCollection
from matplotlib.lines import Line2D

BORDERS = Path("raw/ne_50m_countries.geojson")
BORDERS_URL = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson"
LON0 = -87.5
SYSTEMS = {
    "Silvopastoral": ("#009e73", "o"),
    "Coffee agroforestry": ("#d55e00", "s"),
    "Cocoa agroforestry": ("#0072b2", "D"),
    "Living fence": ("#e69f00", "^"),
}


def eqearth(lon, lat):
    """Equal Earth forward projection, unit sphere (Savric, Patterson and Jenny 2018), centred on LON0."""
    a1, a2, a3, a4, m = 1.340264, -0.081106, 0.000893, 0.003796, np.sqrt(3) / 2
    lam, phi = np.radians(np.asarray(lon, float) - LON0), np.radians(np.asarray(lat, float))
    t = np.arcsin(m * np.sin(phi))
    x = lam * np.cos(t) / (m * (a1 + 3 * a2 * t**2 + t**6 * (7 * a3 + 9 * a4 * t**2)))
    return x, t * (a1 + a2 * t**2 + t**6 * (a3 + a4 * t**2))


def n(x):
    return f"{int(x):,}"


frames = {k: [] for k in ("plots", "trees", "measurements", "regeneration")}
for folder in sorted(Path("data").iterdir()):
    for k in frames:
        f = folder / f"{k}.parquet"
        if f.exists():
            frames[k].append(pd.read_parquet(f))
plots, trees, meas, regen = (pd.concat(frames[k], ignore_index=True) for k in frames)
allmeas = meas
meas = meas[meas["measured"] == "Yes"]
key = ["dataset_id", "plot_id"]
trees = trees.merge(plots[key + ["country", "system"]], on=key)

# ---- map ---------------------------------------------------------------------------------------
if not BORDERS.exists():
    BORDERS.parent.mkdir(exist_ok=True)
    urllib.request.urlretrieve(BORDERS_URL, BORDERS)
world = json.loads(BORDERS.read_text())
polys = []
for f in world["features"]:
    g = f["geometry"]
    for part in [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]:
        ring = np.array(part[0])
        if ring[:, 0].max() < -100 or ring[:, 0].min() > -70 or ring[:, 1].max() < 5 or ring[:, 1].min() > 25:
            continue
        polys.append(np.column_stack(eqearth(ring[:, 0], ring[:, 1])))

fig, ax = plt.subplots(figsize=(9, 6.4))
ax.set_facecolor("#eef3f7")
ax.add_collection(PolyCollection(polys, facecolor="#f6f6f6", edgecolor="#555555", linewidth=0.6))
cells = plots.groupby(["longitude", "latitude", "system"]).agg(plots=("plot_id", "size")).reset_index()
order = list(SYSTEMS)
for (lon, lat), g in cells.groupby(["longitude", "latitude"]):
    k = len(g)
    for i, r in enumerate(g.sort_values("system", key=lambda s: s.map(order.index)).itertuples()):
        dx = (i - (k - 1) / 2) * 0.17  # systems in the same cell sit side by side
        x, y = eqearth(lon + dx, lat)
        colour, marker = SYSTEMS[r.system]
        ax.scatter(x, y, s=38 + 26 * r.plots, marker=marker, color=colour, edgecolor="black", linewidth=0.5, alpha=0.9, zorder=3)
for name, lon, lat in [("Guatemala", -90.6, 15.9), ("Honduras", -86.9, 15.0), ("El Salvador", -88.9, 13.45), ("Nicaragua", -85.3, 12.3)]:
    x, y = eqearth(lon, lat)
    ax.text(x, y, name, ha="center", fontsize=10, color="#666666")
for name, lon, lat in [("Copán", -88.95, 15.45), ("El Cuá", -85.7, 13.75)]:
    x, y = eqearth(lon, lat)
    ax.text(x, y, name, ha="center", fontsize=11, fontweight="bold")
(x0, x1), _ = eqearth([-92.5, -83.0], [14, 14])
_, (y0, y1) = eqearth([LON0, LON0], [11.3, 17.0])
ax.set_xlim(x0, x1)
ax.set_ylim(y0, y1)
ax.set_aspect("equal")
ax.set_xticks([])
ax.set_yticks([])
ax.legend(
    handles=[Line2D([], [], marker=m, linestyle="", color=c, markeredgecolor="black", markersize=9, label=s) for s, (c, m) in SYSTEMS.items()],
    loc="lower left", frameon=True, framealpha=0.95, fontsize=10, title="Larger markers hold more plots",
)
fig.text(0.5, 0.02, f"{len(plots)} plots with {n(len(trees))} trees, placed in cells of 0.1 degree (about 11 km). Equal Earth projection.", ha="center", fontsize=9, color="#555555")
fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.06)
Path("docs").mkdir(exist_ok=True)
fig.savefig("docs/coverage-map.png", dpi=200)

# ---- numbers -----------------------------------------------------------------------------------
L = []
names = trees["name_as_recorded"].nunique()
years = pd.to_datetime(meas["date"]).dt.year.dropna().astype(int)
L.append(
    f"**{n(len(trees))} trees** in **{len(plots)} plots** on **{plots.groupby('dataset_id')['farm_id'].nunique().sum()} farms**, "
    f"measured **{n(len(meas))} times** between {years.min()} and {years.max()}. "
    f"The trees carry {names} names, and every plot was measured {plots['n_evaluations'].min()} or {plots['n_evaluations'].max()} times."
)
L.append("")
L.append(
    "![Map of Central America in the Equal Earth projection. Markers show the plots in Copán, western Honduras, and in El Cuá, northern Nicaragua. "
    "Green circles are silvopastoral plots, vermillion squares coffee agroforestry, blue diamonds cocoa agroforestry and orange triangles living fences. Larger markers hold more plots.](docs/coverage-map.png)"
)
L.append("")
L.append("**Plots and trees by system.**")
L.append("")
L.append("| Country | System | Plots | Trees | Names | Evaluations |")
L.append("|---|---|---:|---:|---:|---|")
for (c, s), g in plots.groupby(["country", "system"], sort=False):
    t = trees[(trees["country"] == c) & (trees["system"] == s)]
    d = pd.to_datetime(g[[k for k in g if k.startswith("date_evaluation_")]].stack().dropna()).dt.year.astype(int)
    L.append(f"| {c} | {s} | {len(g)} | {n(len(t))} | {t['name_as_recorded'].nunique()} | {', '.join(str(y) for y in sorted(d.unique()))} |")
L.append("")

top = trees["name_as_recorded"].value_counts().head(8)
m = meas.merge(trees[key + ["tree_id", "name_as_recorded"]], on=key + ["tree_id"]).dropna(subset=["dbh_cm", "date"])
m["date"] = pd.to_datetime(m["date"])
m = m.sort_values("evaluation")
DOUBT = [8, 17]  # plots whose first date is in doubt, see the known issues of the dataset
mg = m[~m["plot_id"].isin(DOUBT)]
g = mg.groupby(key + ["tree_id"])
span = g.agg(name=("name_as_recorded", "first"), d0=("dbh_cm", "first"), d1=("dbh_cm", "last"), t0=("date", "first"), t1=("date", "last"))
span["years"] = (span["t1"] - span["t0"]).dt.days / 365.25
span = span[span["years"] >= 1]
span["inc"] = (span["d1"] - span["d0"]) / span["years"]
first = m.groupby(key + ["tree_id"]).first()
L.append("**The most frequent trees.** Diameter at breast height is that of the first evaluation. Growth is the change in diameter between the first and the last evaluation of a tree, per year, for trees followed for a year or more. Plots 8 and 17 are left out of growth because their first date is in doubt.")
L.append("")
L.append("| Name as recorded | Trees | Plots | Median diameter (cm) | Median growth (cm a year) | Trees with growth |")
L.append("|---|---:|---:|---:|---:|---:|")
for name, k in top.items():
    t = trees[trees["name_as_recorded"] == name]
    s = span[span["name"] == name]
    L.append(f"| *{name}* | {k} | {t.groupby('dataset_id')['plot_id'].nunique().sum()} | {first[first['name_as_recorded'] == name]['dbh_cm'].median():.1f} | {s['inc'].median():.1f} | {len(s)} |")
L.append("")

fate = allmeas["fate"].dropna().value_counts()
lost = fate.drop("No mortality", errors="ignore")
L.append(
    f"**What happened to the trees.** The fate of a tree is recorded at each evaluation after the first. Of {n(fate.sum())} records, {n(fate.get('No mortality', 0))} found the tree standing, "
    f"and {n(lost.sum())} recorded a loss, " + ", ".join(f"{v} by {k.lower()}" for k, v in lost.items()) + "."
)
L.append("")
if len(regen):
    r1 = regen.groupby("size_class")["count"].sum()
    rn = regen[regen["count"] > 0]
    topr = rn.groupby("name_as_recorded")["count"].sum().sort_values(ascending=False).head(3)
    L.append(
        f"**Natural regeneration.** {n(regen['count'].sum())} young plants were counted in {rn.groupby('dataset_id')['plot_id'].nunique().sum()} plots, under {rn['name_as_recorded'].nunique()} names, "
        + ", ".join(f"{n(v)} as {k.lower()}s" for k, v in r1.sort_values(ascending=False).items())
        + ". The most counted were " + ", ".join(f"*{k}* ({n(v)})" for k, v in topr.items()) + "."
    )
    L.append("")
L.append("Counts cover all evaluations. Growth is a first look and not an analysis. It ignores tree age, site and management, and the known issues of each dataset apply.")

block = "<!-- summary:start -->\n" + "\n".join(L) + "\n<!-- summary:end -->"
readme = Path("README.md")
text = readme.read_text()
if "<!-- summary:start -->" not in text:
    raise SystemExit("README.md has no summary block")
readme.write_text(re.sub(r"<!-- summary:start -->.*?<!-- summary:end -->", lambda _: block, text, flags=re.S))
print("\n".join(L))

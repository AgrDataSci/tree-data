# Builds the tables of the dataset finnfor-agroforestry-hnd-nic from the original InfoStat files of the
# MSc research of Kauê de Sousa at CATIE (Finnfor project). Only a data holder can run it, because the
# originals hold owner names, plot codes with the owner's initials and exact plot coordinates.
#
#   python3 script/build-finnfor.py <folder "base de datos tesis"> <output folder>
#
# What it does to protect the farms: drops the owner name and the community, replaces the plot code by a
# running number, rounds coordinates to one decimal degree (about 11 km) and altitude to 10 m.
# No tree and no measurement is dropped or corrected.
import math
import sys
from pathlib import Path

import pandas as pd

SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
DATASET = "finnfor-agroforestry-hnd-nic"


def read_idb2(path):
    """InfoStat IDB2 is text. After '{block data}' come one case-status value per row, then every column in turn."""
    t = open(path, encoding="latin1").read().replace("\r", "").split("\n")
    rows = int([x for x in t if x.startswith("Rows=")][0][5:])
    names = [x[9:] for x in t if x.startswith("Col.name=")]
    body = t[t.index("{block data}") + 1:][rows:]
    return pd.DataFrame({n: body[k * rows:(k + 1) * rows] for k, n in enumerate(names)})


def num(s):
    return pd.to_numeric(s.str.replace(",", "", regex=False).str.strip().replace("", None), errors="coerce")


def date(s):
    """Dates are stored as day counts (the spreadsheet serial) or as dd/mm/yyyy text."""
    v = pd.to_numeric(s, errors="coerce")
    d = pd.to_datetime(v, unit="D", origin="1899-12-30", errors="coerce")
    txt = pd.to_datetime(s.where(v.isna()), format="%d/%m/%Y", errors="coerce")
    return d.fillna(txt).dt.strftime("%Y-%m-%d")


def utm16n_to_lonlat(e, n):
    """WGS84 UTM zone 16 north to longitude and latitude in degrees."""
    a, f, k0, lon0 = 6378137.0, 1 / 298.257223563, 0.9996, math.radians(-87)
    e2 = f * (2 - f)
    e1 = (1 - math.sqrt(1 - e2)) / (1 + math.sqrt(1 - e2))
    m = n / k0
    mu = m / (a * (1 - e2 / 4 - 3 * e2**2 / 64 - 5 * e2**3 / 256))
    p1 = (mu + (3 * e1 / 2 - 27 * e1**3 / 32) * math.sin(2 * mu) + (21 * e1**2 / 16 - 55 * e1**4 / 32) * math.sin(4 * mu)
          + (151 * e1**3 / 96) * math.sin(6 * mu))
    ep2 = e2 / (1 - e2)
    c1, t1 = ep2 * math.cos(p1)**2, math.tan(p1)**2
    n1 = a / math.sqrt(1 - e2 * math.sin(p1)**2)
    r1 = a * (1 - e2) / (1 - e2 * math.sin(p1)**2)**1.5
    d = (e - 500000) / (n1 * k0)
    lat = p1 - (n1 * math.tan(p1) / r1) * (d**2 / 2 - (5 + 3 * t1 + 10 * c1 - 4 * c1**2 - 9 * ep2) * d**4 / 24
                                           + (61 + 90 * t1 + 298 * c1 + 45 * t1**2 - 252 * ep2 - 3 * c1**2) * d**6 / 720)
    lon = lon0 + (d - (1 + 2 * t1 + c1) * d**3 / 6 + (5 - 2 * c1 + 28 * t1 - 3 * c1**2 + 8 * ep2 + 24 * t1**2) * d**5 / 120) / math.cos(p1)
    return math.degrees(lon), math.degrees(lat)


inv = read_idb2(SRC / "Tesis Kaue Sousa_inventarios_PPMFinnfor.IDB2")
des = read_idb2(SRC / "Tesis Kaue Sousa_descripcion parcelas_PPMFinnfor.IDB2")
reg = read_idb2(SRC / "Tesis Kaue Sousa_regeneracion natural_PPMFinnfor.IDB2")
xls = pd.read_excel(SRC / "base de datos completa_kaue sousa.xlsx")
assert set(inv["Project"]) == {"FINNFOR"} and len(inv) == len(xls) and (inv["Plot"].values == xls["Plot"].values).all()

# ---- running plot and farm numbers, the same as in the first release (order: country, land use, first date, trees, code)
pl = (xls.groupby("Plot").agg(country=("Country", "first"), land=("SystemType", "first"), first=("EvaluationDate1th", "min"), n=("Plot", "size"))
      .reset_index().sort_values(["country", "land", "first", "n", "Plot"]))
PLOT = {p: i + 1 for i, p in enumerate(pl["Plot"])}
xls["plot_id"] = xls["Plot"].map(PLOT)
FARM = {o: i + 1 for i, o in enumerate(xls.sort_values("plot_id", kind="stable")["OwnerName"].drop_duplicates())}
inv["plot_id"] = inv["Plot"].map(PLOT)
inv["farm_id"] = xls["OwnerName"].map(FARM).values
inv["tree_id"] = range(1, len(inv) + 1)  # a tree number can repeat within a plot, so each row gets its own id

# ---- plots
SYSTEM = {"Silvopastoral": "Silvopastoral", "Coffee": "Coffee agroforestry", "Cocoa": "Cocoa agroforestry", "Live-fence": "Living fence"}
des["plot_id"] = des["Plot"].map(PLOT)
assert des["plot_id"].notna().all() and des["plot_id"].is_unique and len(des) == len(PLOT)
ll = [utm16n_to_lonlat(e, n) for e, n in zip(num(des["PlotCoordinateX"]), num(des["PlotCoordinateY"]))]
alt = num(des["Altitude"])
shape = xls.groupby("plot_id")["PlotCategoryCode"].first()
land = xls.groupby("plot_id")["SystemType"].first()
plots = pd.DataFrame({
    "dataset_id": DATASET, "plot_id": des["plot_id"], "farm_id": des["plot_id"].map(inv.groupby("plot_id")["farm_id"].first()),
    "country": des["Country"], "iso3": des["Country"].map({"Honduras": "HND", "Nicaragua": "NIC"}),
    "region": des["Country"].map({"Honduras": "Copán", "Nicaragua": "El Cuá, Jinotega"}), "municipality": des["City"],
    "system": des["SystemType"].map(SYSTEM), "land_use": des["plot_id"].map(land), "plot_shape": des["plot_id"].map(shape),
    "plot_area": num(des["PlotArea"]), "plot_area_unit": des["PlotAreaUnit"].map({"Hectare": "ha", "Linear meter": "m"}),
    "longitude": [round(x[0], 1) for x in ll], "latitude": [round(x[1], 1) for x in ll],
    "altitude_m": (alt / 10).round() * 10})
for k in "1234":
    inv["date_" + k] = date(inv[f"EvaluationDate{k}th"])
    inv["dbh_" + k] = num(inv[f"DBH{k}th(cm)"])
g = inv.groupby("plot_id")
plots["n_trees"] = plots["plot_id"].map(g.size())
plots["n_evaluations"] = plots["plot_id"].map(g.apply(lambda x: sum(bool((x["dbh_" + k] > 0).any()) for k in "1234"), include_groups=False))
for k in "1234":
    # the date most trees of the plot carry at that evaluation
    plots[f"date_evaluation_{k}"] = plots["plot_id"].map(g["date_" + k].agg(lambda s: s.dropna().mode().iloc[0] if s.notna().any() else None))
plots = plots.sort_values("plot_id")
assert plots["system"].notna().all() and plots["plot_area_unit"].notna().all()

# ---- trees
trees = pd.DataFrame({"dataset_id": DATASET, "plot_id": inv["plot_id"], "tree_id": inv["tree_id"], "tree_no": xls["#Tree"].astype(int).values,
                      "name_as_recorded": inv["ScientificName"].str.strip().replace({"Not identified": ""}),
                      "timber": inv["Timber"], "form_factor": num(inv["FormFactor"])})
nm = trees["name_as_recorded"]
trees.insert(5, "rank", ["unidentified" if x == "" else "genus" if x.endswith(" sp.") else "species" for x in nm])

# ---- measurements, one row per tree and evaluation
rows = []
for k in "1234":
    cd = inv[f"CD{k}th(cm)"].str.strip()
    m = pd.DataFrame({"dataset_id": DATASET, "plot_id": inv["plot_id"], "tree_id": inv["tree_id"], "evaluation": int(k), "date": inv["date_" + k],
                      "diameter_class": cd, "dbh_cm": inv["dbh_" + k], "height_total_m": num(inv[f"HTotal{k}th(m)"]),
                      "height_commercial_m": num(inv[f"HCommercial{k}th(m)"]),
                      "volume_commercial_m3": num(inv[f"VolumeCommercial{k}th(m3)"]).round(4), "volume_total_m3": num(inv[f"VolumeTotal{k}th(m3)"]).round(4),
                      "fate": inv[f"TreeMortality{k}th"].str.strip() if k != "1" else ""})
    rows.append(m[cd != ""])
meas = pd.concat(rows, ignore_index=True)
# plots with three evaluations carry an empty fourth one in the source: drop rows of an evaluation the plot never had
nev = plots.set_index("plot_id")["n_evaluations"]
meas = meas[meas["evaluation"] <= meas["plot_id"].map(nev)].copy()
meas["measured"] = (meas["dbh_cm"].fillna(0) > 0).map({True: "Yes", False: "No"})
num_cols = ["dbh_cm", "height_total_m", "height_commercial_m", "volume_commercial_m3", "volume_total_m3"]
meas.loc[meas["measured"] == "No", num_cols] = None
meas["fate"] = meas["fate"].replace({"": None, "Court clandestine": "Illegal logging"})
meas = meas.sort_values(["plot_id", "tree_id", "evaluation"])

# ---- natural regeneration, one row per plot, name, size class and evaluation
reg["plot_id"] = reg["Plot"].map(PLOT)
assert reg["plot_id"].notna().all()
rr = []
for k in "1234":
    rr.append(pd.DataFrame({"dataset_id": DATASET, "plot_id": reg["plot_id"], "name_as_recorded": reg["SpeciesCode"].str.strip(),
                            "size_class": reg["SeedlingClassCode"].str.strip(), "evaluation": int(k), "count": num(reg[f"Quantity{k}th"])}))
regen = pd.concat(rr, ignore_index=True)
regen = regen[regen["evaluation"] <= regen["plot_id"].map(nev)]
regen = regen[regen["count"].notna()].copy()
regen["count"] = regen["count"].astype(int)
regen["date"] = [plots.set_index("plot_id").loc[p, f"date_evaluation_{k}"] for p, k in zip(regen["plot_id"], regen["evaluation"])]
regen = regen.sort_values(["plot_id", "name_as_recorded", "size_class", "evaluation"])

for name, t in [("plots", plots), ("trees", trees), ("measurements", meas), ("regeneration", regen)]:
    t.to_csv(OUT / f"{name}.csv", index=False)
    print(name, t.shape)

# ---- checks that nothing private is left
for t in (plots, trees, meas, regen):
    assert not {"OwnerName", "Plot", "Community", "PlotCoordinateX", "PlotCoordinateY"} & set(t.columns)
owners = {w.lower() for o in xls["OwnerName"].dropna().unique() for w in str(o).split() if len(w) > 3}
for name in ("plots", "trees", "measurements", "regeneration"):
    txt = (OUT / f"{name}.csv").read_text().lower()
    assert not any(code.lower() in txt for code in PLOT), name
    hit = [w for w in owners if w in txt]
    assert not hit, (name, len(hit))
print("privacy checks passed")

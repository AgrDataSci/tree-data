# Builds the tables of the dataset finnfor-agroforestry-hnd-nic from the de-identified table of the
# permanent sample plots (farm-tree-inventory-finnfor.csv, built in AgrDataSci/silvopasture-latam from the
# MSc database of Kauê de Sousa). Run from the project root:
#   python3 script/build-finnfor.py <path to farm-tree-inventory-finnfor.csv>
# The input has no owner names, no plot codes and no coordinates. Nothing is dropped here.
import sys
import pandas as pd

DATASET = "finnfor-agroforestry-hnd-nic"
OUT = f"data/{DATASET}/"

d = pd.read_csv(sys.argv[1])
d = d.reset_index(drop=True)
# a tree number can repeat within a plot (20 rows), so each row of the source gets its own running tree id
d["tree_id"] = range(1, len(d) + 1)

# ---- plots
# the source records the land use and the plot shape. A line is a linear planting of 100 m (living fence).
def system(r):
    if r["plot_shape"] == "Line":
        return "Living fence"
    return {"Pastureland": "Silvopastoral", "Coffee": "Coffee agroforestry", "Cocoa": "Cocoa agroforestry"}[r["land_use"]]

g = d.groupby("plot_id")
plots = g.agg(farm_id=("farm_id", "first"), country=("country", "first"), land_use=("land_use", "first"),
              plot_shape=("plot_shape", "first"), plot_area=("plot_area", "first"), plot_area_unit=("plot_area_unit", "first"),
              n_trees=("tree_id", "size"), date_first_evaluation=("date_1", "min"), date_fourth_evaluation=("date_4", "min")).reset_index()
plots["iso3"] = plots["country"].map({"Honduras": "HND", "Nicaragua": "NIC"})
plots["region"] = plots["country"].map({"Honduras": "Copán", "Nicaragua": "El Cuá, Jinotega"})
plots["system"] = plots.apply(system, axis=1)
# evaluations with at least one diameter recorded in the plot
for k in "1234":
    d["m" + k] = d["dbh_cm_" + k].fillna(0) > 0
plots["n_evaluations"] = plots["plot_id"].map(g.apply(lambda x: sum(bool(x["m" + k].any()) for k in "1234"), include_groups=False))
plots.insert(0, "dataset_id", DATASET)
plots = plots[["dataset_id", "plot_id", "farm_id", "country", "iso3", "region", "system", "land_use", "plot_shape", "plot_area",
               "plot_area_unit", "n_trees", "n_evaluations", "date_first_evaluation", "date_fourth_evaluation"]]

# ---- trees, one row per tree
trees = d[["plot_id", "tree_id", "tree_no", "name_as_recorded", "rank", "timber", "form_factor", "mortality_4"]].copy()
trees = trees.rename(columns={"mortality_4": "fate_at_fourth_evaluation"})
trees.insert(0, "dataset_id", DATASET)

# ---- measurements, one row per tree and evaluation
rows = []
for k in "1234":
    m = pd.DataFrame({"dataset_id": DATASET, "plot_id": d["plot_id"], "tree_id": d["tree_id"], "evaluation": int(k),
                      "date": d["date_" + k] if "date_" + k in d else pd.NA,
                      "diameter_class": d["diameter_class_" + k], "dbh_cm": d["dbh_cm_" + k],
                      "height_total_m": d["height_total_m_" + k], "height_commercial_m": d["height_commercial_m_" + k],
                      "volume_commercial_m3": d["volume_commercial_m3_" + k], "volume_total_m3": d["volume_total_m3_" + k]})
    rows.append(m)
meas = pd.concat(rows, ignore_index=True)
# a tree has no measurement at an evaluation when the source holds no diameter class for it (plots with three evaluations)
meas = meas[meas["diameter_class"].notna()].copy()
# the source writes 0 where a tree was not measured (class CD0) and leaves the diameter empty in class CD.
# Both become empty here, with the class kept as recorded and a flag for whether a diameter was measured.
meas["measured"] = meas["dbh_cm"].fillna(0) > 0
num = ["dbh_cm", "height_total_m", "height_commercial_m", "volume_commercial_m3", "volume_total_m3"]
meas.loc[~meas["measured"], num] = pd.NA
# a commercial height or volume of 0 on a measured tree is kept. It means the tree has no commercial stem yet.
meas["measured"] = meas["measured"].map({True: "Yes", False: "No"})
meas = meas.sort_values(["plot_id", "tree_id", "evaluation"])

for name, t in [("plots", plots), ("trees", trees), ("measurements", meas)]:
    t.to_csv(OUT + name + ".csv", index=False)
    t.to_parquet(OUT + name + ".parquet", index=False)
    print(name, t.shape)

# ---- index of datasets, one row per dataset
ev = meas[meas["measured"] == "Yes"]
index = pd.DataFrame([{
    "dataset_id": DATASET,
    "title": "Permanent sample plots in smallholder agroforestry systems of Honduras and Nicaragua, 2010 to 2014",
    "countries": "HND;NIC", "year_start": 2010, "year_end": 2014,
    "systems": ";".join(sorted(plots["system"].unique())),
    "n_farms": plots["farm_id"].nunique(), "n_plots": len(plots), "n_trees": len(trees), "n_measurements": len(ev),
    "n_taxa": trees["name_as_recorded"].nunique(),
    "producer": "CATIE (Centro Agronómico Tropical de Investigación y Enseñanza), Finnfor project",
    "authors": "de Sousa K; Detlefsen G; de Melo Virginio Filho E; Tobar D; Casanoves F",
    "publications": "10.1007/s10457-015-9846-2;10.1007/s10457-016-9988-x",
    "licence": "CC0-1.0", "access": "first publication", "path": OUT}])
index.to_csv("datasets.csv", index=False)
print(index.T.to_string())

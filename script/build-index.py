# Writes the Parquet copies of every dataset and the index datasets.csv from the CSV tables in data/.
# Needs no private file. Run from the project root after a dataset is built or changed:
#   python3 script/build-index.py
from pathlib import Path

import pandas as pd

INFO = {
    "finnfor-agroforestry-hnd-nic": {
        "title": "Permanent sample plots in smallholder agroforestry systems of Honduras and Nicaragua, 2010 to 2014",
        "producer": "CATIE (Centro Agronómico Tropical de Investigación y Enseñanza), Finnfor project",
        "authors": "de Sousa K; Detlefsen G; de Melo Virginio Filho E; Tobar D; Casanoves F",
        "publications": "10.1007/s10457-015-9846-2;10.1007/s10457-016-9988-x",
        "licence": "CC0-1.0", "access": "first publication"},
}
rows = []
for d in sorted(p for p in Path("data").iterdir() if p.is_dir()):
    t = {f.stem: pd.read_csv(f) for f in sorted(d.glob("*.csv"))}
    for name, x in t.items():
        x.to_parquet(d / f"{name}.parquet", index=False)
    plots, trees, meas = t["plots"], t["trees"], t["measurements"]
    m = meas[meas["measured"] == "Yes"]
    rows.append({"dataset_id": d.name, "title": INFO[d.name]["title"], "countries": ";".join(sorted(plots["iso3"].unique())),
                 "year_start": int(m["date"].dropna().str[:4].min()), "year_end": int(m["date"].dropna().str[:4].max()),
                 "systems": ";".join(sorted(plots["system"].unique())), "n_farms": plots["farm_id"].nunique(), "n_plots": len(plots),
                 "n_trees": len(trees), "n_measurements": len(m), "n_taxa": trees["name_as_recorded"].nunique(),
                 "tables": ";".join(t), **{k: v for k, v in INFO[d.name].items() if k != "title"}, "path": f"data/{d.name}/"})
pd.DataFrame(rows).to_csv("datasets.csv", index=False)
print(pd.DataFrame(rows).T.to_string())

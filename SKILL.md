---
name: "tree-data"
description: "Open tree-level measurements from farms and forests (plots, trees, repeated measurements). Use for questions on tree growth, timber stock, species composition or tree density in agroforestry systems, starting with Honduras and Nicaragua."
---

# tree-data

tree-data is the tree domain of maniva. Always write maniva and tricot in lowercase.

## How to answer a question

1. Read `datasets.csv`. It has one row per dataset with countries, years, systems, counts, producer, publications, licence and path.
2. Read the dataset page (`README.md` in the dataset folder) for the design and the credits.
3. Load the three tables of the dataset. Parquet is fastest and CSV holds the same content.
4. Compute, then report the dataset, plots and evaluations you used and cite its publications.

```python
import pandas as pd
base = "https://raw.githubusercontent.com/AgrDataSci/tree-data/main/data/finnfor-agroforestry-hnd-nic/"
plots = pd.read_parquet(base + "plots.parquet")
trees = pd.read_parquet(base + "trees.parquet")
meas = pd.read_parquet(base + "measurements.parquet")
d = meas.merge(trees, on=["dataset_id", "plot_id", "tree_id"]).merge(plots, on=["dataset_id", "plot_id"])
```

## The tables

- `plots` joins to the others by `dataset_id` and `plot_id`.
- `trees` has one row per tree, with `tree_id` unique within a dataset. `tree_no` is the number written in the field and can repeat within a plot, so never join on it.
- `measurements` has one row per tree and evaluation, with the `fate` of the tree from the second evaluation on. Use rows with `measured` equal to `Yes` for any figure. Rows with `No` record that the tree was listed but has no diameter at that evaluation.

- `regeneration` has one row per plot, species, size class and evaluation, with the number of seedlings, saplings and young trees counted. Not every dataset has it. `datasets.csv` lists the tables of each dataset.

Columns are in `metadata/data-dictionary.csv`.

## Rules that avoid wrong answers

- Per hectare values need the plot area. Living fences are lines of 100 m, with `plot_area_unit` equal to `m`. Never divide by their `plot_area` as if it were hectares. The source publication converted living fences to hectares with a factor of 0.4.
- For growth per year, divide by the time between the dates of the two evaluations, from `measurements` or from `plots`. Check that the dates of a plot are in order before you use them.
- A missing measurement is not a dead tree. Read `fate` in `measurements` to know whether a tree was thinned, harvested or died.
- Volumes are as computed in the source file with the form factor in `trees`. Recompute from diameter and height when you need another method.
- Names are as recorded in the field. Check them against a taxonomic backbone before joining with trait data.
- Coordinates are rounded to one decimal degree, about 11 km, to protect the farms. They are good for climate and soil from environment-data, and you must say the location is approximate. Never try to recover the exact place.
- Regeneration counts are plants per plot. The sampled area is not recorded, so do not turn them into plants per hectare without saying what you assumed.

## Related layers

- maniva, https://raw.githubusercontent.com/AgrDataSci/maniva/main/SKILL.md
- environment-data, https://raw.githubusercontent.com/AgrDataSci/environment-data/main/SKILL.md

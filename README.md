# tree-data

<!-- badges: start -->
[![Project Status: WIP](https://www.repostatus.org/badges/latest/wip.svg)](https://www.repostatus.org/#wip)
[![Lifecycle: experimental](https://img.shields.io/badge/lifecycle-experimental-orange.svg)](https://lifecycle.r-lib.org/articles/stages.html#experimental)
[![Data licence: CC0 1.0](https://img.shields.io/badge/data-CC0%201.0-lightgrey.svg)](https://creativecommons.org/publicdomain/zero/1.0/)
<!-- badges: end -->

Open measurements of trees on farms and in forests, one tree at a time, ready for people and AI assistants to use. tree-data is the tree domain of [maniva](https://github.com/AgrDataSci/maniva), an open commons for agricultural research.

## Use it

You need no code. This repo is under construction and is not yet connected to maniva. Once it is, you will

1. Copy the maniva link, `https://github.com/AgrDataSci/maniva`.
2. Paste it into Claude or ChatGPT. These are the assistants maniva is tested with. Gemini and Copilot give weaker answers for now, and others such as DeepSeek are untested.
3. Ask your question in plain words, for example "How fast does *Cedrela odorata* grow in coffee farms of Nicaragua and Honduras?"

The assistant reads the tree measurements behind the answer and tells you which plots, years and publications it used. Plain words are explained in the [maniva glossary](https://github.com/AgrDataSci/maniva/blob/main/GLOSSARY.md). Tell us what worked and what did not in the [feedback form](https://forms.gle/iJqjqCWhWVify6mH6).

AI assistants, read [`AGENTS.md`](AGENTS.md) and [`SKILL.md`](SKILL.md) before anything else.

---

*Everything below is for people who work with the files and the code.*

## What is here

The unit of the data is the tree. A tree in a pasture, in a coffee farm or in a forest inventory plot is the same kind of record, with a plot, a name, a diameter, a height and a date. Each dataset keeps its own producers, funders, licence and publications.

Start with [`datasets.csv`](datasets.csv), the index with one row per dataset.

| Dataset | Countries | Years | Plots | Trees | Measurements | Licence |
|---|---|---|---|---|---|---|
| [`finnfor-agroforestry-hnd-nic`](data/finnfor-agroforestry-hnd-nic/) | Honduras, Nicaragua | 2010 to 2014 | 30 | 1,046 | 3,320 | CC0 1.0 |

Every dataset has the same three core tables, as CSV and as Parquet. A dataset can add a fourth one for natural regeneration.

- `plots`, one row per plot
- `trees`, one row per tree
- `measurements`, one row per tree and evaluation
- `regeneration`, one row per plot, species, size class and evaluation

The columns are described in [`metadata/data-dictionary.csv`](metadata/data-dictionary.csv).

## The first dataset

`finnfor-agroforestry-hnd-nic` holds the permanent sample plots of the MSc research of Kauê de Sousa at CATIE, within the Finnfor project. Trees were measured in silvopastoral systems, coffee and cocoa farms and living fences of smallholder farmers in Copán (Honduras) and El Cuá (Nicaragua) between 2010 and 2014. The data are behind two publications and were not public before. Plots carry coordinates rounded to about 11 km, every evaluation has its date, and the fate of each tree and the natural regeneration are recorded. See the [dataset page](data/finnfor-agroforestry-hnd-nic/README.md) for the design, the credits and the known issues.

## How to cite

Cite the publications of the dataset you use, and this repo. Each dataset page lists its publications. [`CITATION.cff`](CITATION.cff) holds the citation of the repo. A DOI will follow with the first versioned release.

## Licence

Data produced by the team are released under [CC0 1.0](LICENSE-DATA.md). Code in `script/` is under the [MIT licence](LICENSE). Datasets from other producers keep their own licence, stated in `datasets.csv`. CC0 carries no legal duty to cite. We ask you to cite as a community norm, so credit reaches the people who measured the trees.

## Related

- [maniva](https://github.com/AgrDataSci/maniva), the entry point to all layers
- [environment-data](https://github.com/AgrDataSci/environment-data), climate and soil data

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

## At a glance

<!-- summary:start -->
**1,046 trees** in **30 plots** on **19 farms**, measured **3,320 times** between 2010 and 2014. The trees carry 52 names, and every plot was measured 3 or 4 times.

![Map of Central America in the Equal Earth projection. Markers show the plots in Copán, western Honduras, and in El Cuá, northern Nicaragua. Green circles are silvopastoral plots, vermillion squares coffee agroforestry, blue diamonds cocoa agroforestry and orange triangles living fences. Larger markers hold more plots.](docs/coverage-map.png)

**Plots and trees by system.**

| Country | System | Plots | Trees | Names | Evaluations |
|---|---|---:|---:|---:|---|
| Honduras | Coffee agroforestry | 7 | 191 | 26 | 2011, 2012, 2014 |
| Honduras | Silvopastoral | 7 | 400 | 7 | 2010, 2011, 2012, 2013, 2014 |
| Honduras | Living fence | 3 | 49 | 3 | 2011, 2012, 2014 |
| Nicaragua | Cocoa agroforestry | 3 | 67 | 15 | 2010, 2011, 2012, 2014 |
| Nicaragua | Coffee agroforestry | 4 | 86 | 11 | 2010, 2011, 2012, 2014 |
| Nicaragua | Living fence | 3 | 75 | 10 | 2010, 2011, 2012, 2014 |
| Nicaragua | Silvopastoral | 3 | 178 | 17 | 2010, 2011, 2012, 2014 |

**The most frequent trees.** Diameter at breast height is that of the first evaluation. Growth is the change in diameter between the first and the last evaluation of a tree, per year, for trees followed for a year or more. Plots 8 and 17 are left out of growth because their first date is in doubt.

| Name as recorded | Trees | Plots | Median diameter (cm) | Median growth (cm a year) | Trees with growth |
|---|---:|---:|---:|---:|---:|
| *Pinus oocarpa* | 337 | 7 | 39.0 | 0.7 | 204 |
| *Cedrela odorata* | 108 | 11 | 28.9 | 1.4 | 107 |
| *Cordia alliodora* | 93 | 15 | 21.9 | 0.8 | 91 |
| *Tabebuia rosea* | 81 | 6 | 18.9 | 0.7 | 81 |
| *Dalbergia sp.* | 67 | 4 | 9.8 | 1.2 | 64 |
| *Byrsonima crassifolia* | 46 | 6 | 14.5 | 0.6 | 30 |
| *Inga sp.* | 38 | 13 | 19.2 | 1.0 | 30 |
| *Swietenia macrophylla* | 35 | 5 | 26.2 | 1.1 | 35 |

**What happened to the trees.** The fate of a tree is recorded at each evaluation after the first. Of 2,492 records, 2,376 found the tree standing, and 116 recorded a loss, 59 by thinning, 29 by final harvest, 17 by natural causes, 6 by wind, 2 by illegal logging, 2 by diseases, 1 by fire.

**Natural regeneration.** 4,801 young plants were counted in 23 plots, under 52 names, 2,147 as seedlings, 1,959 as saplings, 695 as young trees. The most counted were *Tabebuia rosea* (1,709), *Psidium guajava* (1,071), *Quercus sp.* (358).

Counts cover all evaluations. Growth is a first look and not an analysis. It ignores tree age, site and management.
<!-- summary:end -->

The block above is written by `script/readme-summary.py` from the tables, so it always matches the data.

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

## The dataset

`finnfor-agroforestry-hnd-nic` holds the permanent sample plots of the MSc research of Kauê de Sousa at CATIE, within the Finnfor project. Trees were measured in silvopastoral systems, coffee and cocoa farms and living fences of smallholder farmers in Copán (Honduras) and El Cuá (Nicaragua) between 2010 and 2014. The data are behind two publications and were not public before. Plots carry coordinates rounded to about 11 km, every evaluation has its date, and the fate of each tree and the natural regeneration are recorded. The repo currently holds two sources of data, the plots of Copán in Honduras and the plots of El Cuá in Nicaragua. See the [dataset page](data/finnfor-agroforestry-hnd-nic/README.md) for the design and the credits.

## How to cite

To cite the data, cite the paper below. This is the recommended citation.

de Sousa KFD, Detlefsen G, de Melo Virginio Filho E, Tobar D, Casanoves F (2016) Timber yield from smallholder agroforestry systems in Nicaragua and Honduras. Agroforestry Systems 90(2):207–218. https://doi.org/10.1007/s10457-015-9846-2

[`CITATION.cff`](CITATION.cff) holds the citation of the repo. A DOI will follow with the first versioned release.

## Licence

Data produced by the team are released under [CC0 1.0](LICENSE-DATA.md). Code in `script/` is under the [MIT licence](LICENSE). Datasets from other producers keep their own licence, stated in `datasets.csv`. CC0 carries no legal duty to cite. We ask you to cite as a community norm, so credit reaches the people who measured the trees.

## Related

- [maniva](https://github.com/AgrDataSci/maniva), the entry point to all layers
- [environment-data](https://github.com/AgrDataSci/environment-data), climate and soil data

# Permanent sample plots in smallholder agroforestry systems of Honduras and Nicaragua, 2010 to 2014

`finnfor-agroforestry-hnd-nic`

Trees measured again and again in the same plots on smallholder farms, to learn how much timber grows in pastures, coffee and cocoa farms and living fences. The plots were set up by the MSc research of Kauê de Sousa at CATIE (Centro Agronómico Tropical de Investigación y Enseñanza, Costa Rica) within the Finnfor project. These data were not public before.

## Design

- Study regions. Copán in Honduras (municipalities of Copán Ruinas, Nueva Arcadia and Santa Rita) and El Cuá in Jinotega, Nicaragua, in the buffer area of the Bosawás Biosphere Reserve.
- Farms. Smallholder farms with at least one commercial timber species, selected through the CATIE projects Mesoterra, CAFNET and Finnfor.
- Plots. Circles of 0.5 ha in pastures, rectangles of 0.1 ha in coffee and cocoa farms, and lines of 100 m in living fences.
- Evaluations. Four in Nicaragua and three in Honduras. The publications give 2010, 2011, 2012 and 2014 for Nicaragua and 2011, 2012 and 2014 for Honduras.
- Measurements. Diameter at breast height, total and commercial height, and the volumes computed from them with a form factor. The fate of each tree (alive, thinned, harvested, dead) was recorded from the second evaluation on.
- Natural regeneration. Seedlings, saplings and young trees counted by species in 23 of the 30 plots at every evaluation, 4,801 plants in all.

| Country | System | Plots | Trees |
|---|---|---|---|
| Honduras | Silvopastoral | 7 | 400 |
| Honduras | Coffee agroforestry | 7 | 191 |
| Honduras | Living fence | 3 | 49 |
| Nicaragua | Silvopastoral | 3 | 178 |
| Nicaragua | Coffee agroforestry | 4 | 86 |
| Nicaragua | Cocoa agroforestry | 3 | 67 |
| Nicaragua | Living fence | 3 | 75 |
| Total | | 30 | 1,046 |

The 1,046 trees have 3,320 measurements with a diameter and carry 52 names. *Pinus oocarpa*, *Cedrela odorata*, *Cordia alliodora* and *Tabebuia rosea* are the most frequent.

## Files

- `plots.csv` and `plots.parquet`, one row per plot
- `trees.csv` and `trees.parquet`, one row per tree
- `measurements.csv` and `measurements.parquet`, one row per tree and evaluation
- `regeneration.csv` and `regeneration.parquet`, one row per plot, species, size class and evaluation

Columns are described in [`metadata/data-dictionary.csv`](../../metadata/data-dictionary.csv). The tables are built by [`script/build-finnfor.py`](../../script/build-finnfor.py) from the original InfoStat files of the thesis, which only the data holder has.

## Privacy

Owner names and community names are removed. Plot codes held the owner's initials and are replaced by running numbers. Coordinates are rounded to one decimal degree, about 11 km, and altitude to 10 m.

## Known issues

Nothing was corrected. Check these before you compute growth or volume.

- The publications report 28 plots and this file holds 30. Nicaragua has one coffee plot and one living fence more than the publications.
- Two plots in Honduras have a first date outside the season of the others (plot 8 in January 2010 and plot 17 in May 2013, which is after its second evaluation). One coffee plot in Nicaragua (plot 25) has its second date five days after the first.
- Plot 28 is recorded with 1.0 ha, against 0.5 ha for the other pasture plots.
- A tree number repeats within a plot for 20 rows. Use `tree_id`.
- Tree 1020 in plot 30 goes from 88 cm to 150 cm in diameter between two evaluations, which looks like a typing error.
- One measured tree has a total height of 0.
- 22 trees were not identified and 144 are identified to genus.
- Names are as recorded and some are old or misspelled, such as *Cinnamomun costaricanum* and *Bombacopsis quinata*.
- Three plots have no altitude.
- The area sampled for natural regeneration is not in the source file. Read the counts as plants per plot.
- Stem form and health, recorded in 2014, and the farmer interviews and financial model of the first publication are not in this dataset.

## Credits

Kauê de Sousa, Guillermo Detlefsen, Elias de Melo Virginio Filho, Diego Tobar and Fernando Casanoves, with the farmers and field technicians who set up and measured the plots.

The research was funded by the Ministry of Foreign Affairs of Finland through the Finnfor project (CATIE, Costa Rica) and by Natura Inovação e Tecnologia de Produtos (Brazil) through the Programa Natura Campus.

## Publications to cite

- de Sousa KFD, Detlefsen G, de Melo Virginio Filho E, Tobar D, Casanoves F (2016) Timber yield from smallholder agroforestry systems in Nicaragua and Honduras. Agroforestry Systems 90(2):207–218. https://doi.org/10.1007/s10457-015-9846-2
- de Sousa K, Detlefsen G, Tobar D, de Melo Virginio Filho E, Casanoves F (2017) Population dynamic and management of *Pinus oocarpa* and *Tabebuia rosea* within silvopastoral systems in Central America. Agroforestry Systems 91:1119–1127. https://doi.org/10.1007/s10457-016-9988-x

## Licence

CC0 1.0. We ask you to cite the publications above.

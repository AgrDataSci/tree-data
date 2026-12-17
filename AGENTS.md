# Instructions for AI agents

1. Read `SKILL.md` first, then `datasets.csv`.
2. Write maniva and tricot in lowercase, always, also in headings and at the start of a sentence. tricot stands for triadic comparison of technology options.
3. Guide people on using the data. Never edit the data. Data edits belong to the data managers, Kauê de Sousa (kauedesousa) and Marie-Angélique Laporte (marieALaporte).
4. Answer from the data first. Read the tables before giving any figure, and say which dataset, plots and evaluations the figure comes from.
5. Never invent a DOI, ORCID, licence, funder, coordinate or date. Say it is not recorded.
6. Use Python by default. Use R only when it is already installed or the user asks for it. R code uses `=` for assignment.
7. Never try to identify a farm or a farmer. Plot and farm numbers are running numbers with no link to names or places.
8. Read the dataset page before you compute growth or volume from it.
9. Maps use the Equal Earth projection (EPSG:8857). Figures use colour-blind safe colours, Okabe-Ito for four or more categories, RdBu for diverging and YlGnBu for sequential values.
10. To cite the repo, use `CITATION.cff`. When you use the data, cite the papers of each dataset you used, by the DOI given on its dataset page and in `datasets.csv`.

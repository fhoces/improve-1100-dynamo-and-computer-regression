# The Dynamo and the Computer (David, 1990): the regression of the 1989 companion, rerun

What this folder holds, how it was checked and what it does not do: see [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

- `code/` reads Table 5 and footnote 18 from the author's public 1989 paper and runs the regression and the prediction.
- `test/` compares the results with the numbers printed in footnotes 17 and 18, runs planted errors and writes diagnostics.
- `out/` holds our results. `log/frozen.txt` is the note written before any regression was run.
- `inputs/SOURCES.tsv` gives the address and checksum of the one input. Download it into `inputs/`.

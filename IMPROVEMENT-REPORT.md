# Improvement report: The Dynamo and the Computer (David, 1990)

| | |
|---|---|
| Study | The Dynamo and the Computer: An Historical Perspective on the Modern Productivity Paradox |
| Authors | Paul A. David, 1990 |
| Version used | American Economic Review 80(2), Papers and Proceedings, pp. 355-361 (https://www.jstor.org/stable/2006600), with its 1989 companion by the same author, Warwick Economic Research Paper No. 339 (https://warwick.ac.uk/fac/soc/economics/research/workingpapers/1989-1994/twerp339.pdf) |
| Census score before | 2 of 6: method described in detail; no code or data published |
| Census score after | 5 of 6 since 29 December 2026 (matches, from processed data or inputs as printed), under the match rule of that date: within 10 percent of the printed number (note of 29 December 2026 below). Before: 4 of 6: the regression and the prediction run from the values printed in the companion and the main number misses; marks "inputs as printed", "scored on a secondary output" |
| Date | 28 December 2026 |
| Done by | Opus 5.5, under the census project's improvement protocol |
| Cost | 4.03 dollars at API list prices: 1.60 for the searches, the code and its checks and 2.43 for the second check and this repository |

## 1. Summary
The essay states that about half of the 5 point acceleration of US manufacturing productivity growth in the 1920s is accounted for by the growth of electric motor capacity, and it sends the reader to the author's 1989 paper for the calculation. No code or data were published. This improvement reruns that calculation from the values the 1989 paper prints and finds a predicted acceleration of 2.36 points (46 percent of 5.12) against the printed 2.42 (47 percent): the words of the essay hold, the printed digits are not reproduced, so the score is 4.

## 2. What the authors published
The essay (no tables, no data) and the 1989 companion paper, which prints the data of the regression (its Table 5, 15 industries), the regression results (footnote 17, printed p. 26) and the prediction (footnote 18, printed p. 27). Searched on 28 December 2026: GitHub repositories (two searches, nothing), DataCite (nothing), Zenodo (nothing related), Harvard Dataverse (the site refused the script; for the browser). Earlier searches by the census, 1 December 2026: the article's pages, GitHub, Zenodo, OSF (down), Dataverse, two web searches; nothing.

## 3. What was improved
A short program reads the 15 rows of Table 5 and the two inputs of footnote 18 directly from the text layer of the public 1989 paper, after checking the file's checksum. It runs the regression that footnote 17 describes (the energy-adjusted acceleration of each industry's productivity growth, Table 5 column 2, on the 1929/1919 ratio of its secondary electric motor capacity, column 3), predicts the acceleration at the ratio for all manufacturing (1.81), and divides by the 5.12 point acceleration of the paper's Table 2. Folder `code/`. Tests and the checks against the printed numbers are in `test/`.

## 4. How it was checked
Every printed number was required to match to its printed digits, because a 4 percent band around 2.42 would also pass a slope of zero. Results, ours against printed: intercept 0.303 against 0.226; its standard error 1.019 against 0.973; slope 1.136 against 1.21; its standard error 0.529 against 0.508; adjusted R squared 0.205 against 0.251; F 4.61 against 5.68; predicted acceleration 2.358 against 2.42; share 0.461 against 0.473. All eight miss. The parse of Table 5 was compared cell by cell with two copies typed by eye from the scan, by the builder and by the second checker (60 of 60 cells each); the test keeps a checksum of that parse. Our fit equals a fit by the textbook formulas on the parsed table. The rule stated under Table 5 for the two machinery rows (column 2 is 0.71 times column 1) holds for both rows. Five planted errors (no intercept, the other productivity column, the reverse regression, one row dropped, the wrong capacity column) each move the prediction or the slope away from our own result, and a missing or wrong input file stops the run.

Second check, by a new agent that did not build it. It typed Table 5 again from page images and ran its own regression before opening this code: the same numbers to four decimals. It found one weak test: the planted errors were first compared with the printed 2.42 and 1.21, which our own result already misses, so they could not fail. They now compare with our own result, and two checks were added (the checksum of the parse and the textbook fit). Two errors planted in a copy (one changed row in the regression, one changed cell in the parse) were each caught. The main number did not move.

Diagnostic of the miss (it carries no level). A least squares line with an intercept passes through the means of the data it was fitted on. The printed line, at the mean of column 3 of the printed table (1.785), gives 2.386, while the mean of column 2 is 2.330. So the printed regression was not fitted on exactly the 15 rows as printed (or it was weighted, which the paper does not say). The printed statistics agree with each other (the printed F equals the squared ratio of slope to standard error, and the adjusted R squared follows from F). Which value differs cannot be told from the paper. The second check tried other forms after the miss: the log of the capacity ratio, weights from column 4, the machinery rows unscaled, any single cell changed, any two cells of a column swapped. None gives the printed results. One more observation: the rows of Table 5 run from the highest to the lowest value of column 2 within each block, except Lumber products (3.42, printed between 4.10 and 3.90). With 3.92 for that row the prediction is 2.39 and the slope 1.20, still a miss. Only a second change, to a cell that the scan shows clearly, comes within one unit of the last printed digit of every number, and several such pairs do so. No form found gives all the printed numbers.

A second observation. The ratio for all manufacturing (1.81) is close to the average ratio of the 15 industries (1.79), so the prediction is close to the average acceleration of the 15 industries (2.33 points) whatever the slope. The 95 percent interval of our prediction runs from 1.53 to 3.18 points, 30 to 62 percent of 5.12.

## 5. What it does not do
It does not rebuild Table 5 from its sources (Woolf 1984, Table 2; DuBoff 1979, Tables E-12c,d, 13 and 26), which are not public. It does not recompute the 5.12 point acceleration from Kendrick (1961): the publisher's site refused the script. It does not reproduce the printed regression. It says nothing about computers or AI: the quantitative result is about electrification in the 1920s.

## 6. Choices the paper does not state
Unweighted least squares with an intercept and classical standard errors (the paper says "simple linear (OLS)"); the two-decimal values as printed; all 15 industries (why these 15 is not stated). Details in `out/choices.tsv`.

## 7. How to get the data
One input: the author's 1989 paper, a public PDF on the Warwick economics working paper site (address above; checksum in `inputs/SOURCES.tsv`). Download it into an inputs folder. The repository holds no data.

## 8. How to run it
Python 3.11 with NumPy and PyMuPDF. From the folder `improved/`, with the 1989 paper downloaded into `inputs/`: `python3 code/run_all.py inputs` writes the results; `python3 test/test_all.py inputs` writes `out/checks.txt` and `out/diagnostics.txt`. The second command ends with an error code because the checks against the printed numbers fail (the miss).

## 9. Files
`improved/code/read_companion.py` (reads Table 5 and footnote 18 from the PDF), `improved/code/run_all.py` (regression, prediction, share), `improved/code/choices.tsv`; `improved/test/test_all.py` (checks against the printed numbers, checks of our own chain, planted errors, diagnostics); `improved/out/` (results, checks, choices, diagnostics); `improved/log/frozen.txt` (the note written before any regression was run); `improved/inputs/SOURCES.tsv` (address and checksum of the one input). Nothing of the author's is included: no copy of the papers and no typed copy of their tables.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. This report was written under the earlier rule (within 4 percent, and in some cases rounding to the printed digits). Nothing in the code or the outputs changed. The two numbers that the rule fixed before the run names are both within 10 percent: the prediction, 2.36 against 2.42 (2.5 percent below), and the slope, 1.136 against 1.21 (6.1 percent below). A match. A known wrong version, a slope of zero, predicts about 2.33, which also falls within 10 percent. The project lead chose that a known wrong version inside the threshold does not make a match a miss; it is said beside the result, as here. The intercept, a side number, still misses (0.303 against 0.226).

29 December 2026: level 4 to 5, match rule changed to within 10 percent of the printed number (was 4 percent and rounding).

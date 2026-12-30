# Improvement of "The Dynamo and the Computer: An Historical Perspective on the Modern Productivity Paradox" (Paul A. David)

American Economic Review 80(2), Papers and Proceedings, May 1990, pp. 355-361.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

**Level since 29 December 2026: 5 of 6.** The census project's match rule changed that day to within 10 percent of the printed number, with no rounding condition; see the note of that date at the end of the report. 29 December 2026: level 4 to 5, match rule changed to within 10 percent of the printed number (was 4 percent and rounding).

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written by the
census project, that reruns the regression behind the essay's statement that about half of the 1920s acceleration of US manufacturing
productivity growth is accounted for by the growth of electric motor capacity. The essay sends the reader to the author's 1989 paper for the
calculation. The code reads the values printed in that paper (Table 5 and footnote 18) and compares its results with footnotes 17 and 18.
Everything is in `improved/`. It holds none of the author's materials and no input data.

## Where to get the original materials

- **The essay**: https://www.jstor.org/stable/2006600 (American Economic Association). The author published no code and no data for it.
  Section 2 of the report lists the places searched.
- **The 1989 companion paper** (public): P. A. David, "Computer and Dynamo: The Modern Productivity Paradox in a Not-Too-Distant Mirror",
  Warwick Economic Research Paper No. 339, https://warwick.ac.uk/fac/soc/economics/research/workingpapers/1989-1994/twerp339.pdf.
  Its first page asks readers not to quote it without the author's permission, so this repository holds no copy of it and no typed copy
  of its tables. The code reads the user's own download and checks its checksum (in `improved/inputs/SOURCES.tsv`).
- **The sources of Table 5** (Woolf 1984, Explorations in Economic History; DuBoff 1979, Arno Press) and of the 5.12 point acceleration
  (Kendrick 1961, NBER): published books and articles, not used here beyond the values the 1989 paper prints.

## Running

Python 3 with NumPy and PyMuPDF. From `improved/`, with `twerp339.pdf` downloaded into `inputs/`:

    python3 code/run_all.py inputs        # regression, prediction and share; writes out/results.tsv
    python3 test/test_all.py inputs       # checks against the printed numbers, planted errors, diagnostics; writes out/checks.txt

The second command ends with an error code, because the checks against the printed numbers fail (the result misses them).

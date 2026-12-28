"""Read the regression inputs from the text layer of the author's public 1989 companion paper.

P. A. David (1989), "Computer and Dynamo: The Modern Productivity Paradox in a Not-Too-Distant Mirror",
Warwick Economic Research Paper No. 339. Table 5 is on PDF page 39; footnote 18 is on PDF page 29.
No number of the paper is typed here: every value comes from the PDF.
"""
import hashlib
import re
import sys

import fitz  # PyMuPDF

SHA256 = "96ff64ed26d6365435927bebff98aad57f238ef79f210946f670eab9bf13c71a"
TABLE5_PAGE = 39  # PDF page, 1-based (printed pages carry no number on the tables)
FN18_PAGE = 29    # PDF page of footnote 18 (printed page 27)

# Industry names in the scan lose their first letter in the text layer; each row is named by a stem it keeps.
# Order matters: "non-electrical" must be tried before "electrical".
STEMS = [
    ("non-electrical", "Machinery, non-electrical"),
    ("electrical", "Machinery, electrical"),
    ("aper", "Paper products"),
    ("eather", "Leather products"),
    ("tone", "Stone, clay, glass"),
    ("umber", "Lumber products"),
    ("extiles", "Textiles"),
    ("hemicals", "Chemicals"),
    ("etroleum", "Petroleum and coal products"),
    ("steel", "Iron and steel"),
    ("ood", "Food products"),
    ("onferrous", "Nonferrous metals"),
    ("ubber", "Rubber"),
    ("rinting", "Printing and publishing"),
    ("ransportation", "Transportation equipment"),
]

NUM = r"(-?\d+\.\d+)"
ROW = re.compile(r"([A-Za-z?:;'.,&\- ]+?)\s*" + r"\s+".join([NUM] * 4))


def open_pdf(path):
    data = open(path, "rb").read()
    got = hashlib.sha256(data).hexdigest()
    if got != SHA256:
        sys.exit(f"STOP: {path} is not the expected file (sha256 {got})")
    return fitz.open(stream=data, filetype="pdf")


def table5(doc):
    """Return a list of dicts: industry, col1 (Kendrick), col2 (Woolf, ACCEL), col3 (CHSEMHP), col4."""
    text = doc[TABLE5_PAGE - 1].get_text()
    if "Table 5" not in text:
        sys.exit("STOP: Table 5 not found on the expected page")
    body = text.split("(4)", 1)[1].split("Sources:", 1)[0]
    body = re.sub(r"\s+", " ", body)
    rows = []
    for m in ROW.finditer(body):
        name = m.group(1).strip()
        label = next((full for stem, full in STEMS if stem in name), None)
        if label is None:
            sys.exit(f"STOP: unknown industry name in Table 5: {name!r}")
        rows.append({"industry": label, "col1": float(m.group(2)), "col2": float(m.group(3)),
                     "col3": float(m.group(4)), "col4": float(m.group(5))})
    if len(rows) != 15 or len({r["industry"] for r in rows}) != 15:
        sys.exit(f"STOP: Table 5 parse gave {len(rows)} rows, expected 15 distinct industries")
    return rows


def footnote18(doc):
    """Return (aggregate CHSEMHP 1929/1919 from DuBoff, acceleration of TFP growth from Table 2 col. 4)."""
    text = re.sub(r"\s+", " ", doc[FN18_PAGE - 1].get_text())
    m1 = re.search(r"\(i\.e\., CHSEMHP\) is " + NUM, text)
    m2 = re.search(r"TFP growth rate ac- ?celerated by " + NUM + " percentage points", text)
    if not (m1 and m2):
        sys.exit("STOP: footnote 18 inputs not found on the expected page")
    return float(m1.group(1)), float(m2.group(1))

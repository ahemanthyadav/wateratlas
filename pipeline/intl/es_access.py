"""Spain: dump the one table of a SINAC Microsoft Access file to a gzipped CSV.

Usage:  uv run --with access-parser python -m pipeline.intl.es_access <in.accdb> <out.csv.gz>

mdbtools is not installed here, so the file is read with the pure-Python
access-parser package (run through `uv run --with`, not a project dependency).
access-parser parses a whole table into memory; the SINAC tables hold 5-7
million rows, so the data pages are parsed a slice at a time and written out
as they go. A row whose columns came back with unequal lengths (a record the
parser could not read completely) is counted and dropped, never shifted.
"""
from __future__ import annotations

import csv
import gzip
import sys
from collections import defaultdict

from access_parser import AccessParser

SLICE = 2000  # data pages per slice


def dump(src: str, dest: str) -> None:
    db = AccessParser(src)
    tables = [t for t in db.catalog if not t.startswith(("MSys", "f_"))]
    if len(tables) != 1:
        sys.exit(f"{src}: expected one user table, found {tables}")
    tb = db.get_table(tables[0])
    cols = [c.col_name_str for c in tb.columns.values()]
    pages = tb.table.linked_pages
    n_rows = n_bad = 0
    with gzip.open(dest, "wt", newline="", encoding="utf-8", compresslevel=3) as f:
        w = csv.writer(f)
        w.writerow(cols)
        for i in range(0, len(pages), SLICE):
            tb.table.linked_pages = pages[i:i + SLICE]
            tb.parsed_table = defaultdict(list)
            d = tb.parse()
            lens = {len(d.get(c, [])) for c in cols}
            if len(lens) != 1:
                # Rare: re-parse page by page and drop only the pages that misalign.
                for p in pages[i:i + SLICE]:
                    tb.table.linked_pages = [p]
                    tb.parsed_table = defaultdict(list)
                    d1 = tb.parse()
                    l1 = {len(d1.get(c, [])) for c in cols}
                    if len(l1) != 1:
                        n_bad += max(l1)
                        continue
                    n = l1.pop()
                    w.writerows(zip(*(d1.get(c, [None] * n) for c in cols)))
                    n_rows += n
                continue
            n = lens.pop()
            w.writerows(zip(*(d[c] for c in cols)))
            n_rows += n
            if (i // SLICE) % 20 == 0:
                print(f"  {src.rsplit('/', 1)[-1]}: {i + SLICE:,}/{len(pages):,} pages, {n_rows:,} rows", flush=True)
    print(f"  {dest.rsplit('/', 1)[-1]}: {n_rows:,} rows written, {n_bad:,} unreadable rows dropped", flush=True)
    if n_bad > 0.001 * max(n_rows, 1):
        sys.exit(f"{src}: too many unreadable rows ({n_bad:,})")


if __name__ == "__main__":
    dump(sys.argv[1], sys.argv[2])

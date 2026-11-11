#!/usr/bin/env python3
"""Add BibTeX for every extraction-table paper to the thesis bibliography (stdlib only).

Usage (from 02-literature/):
    python3 tools/candidates2bib.py            # dry run: print what would be added
    python3 tools/candidates2bib.py --write    # append to ../07-thesis/references.bib + fill `bibkey`

For each row of extraction-table.csv:
  - already in references.bib (same arXiv id, or listed in KNOWN) -> reuse that key
  - arXiv id   -> entry from the arXiv API (authors' own metadata), as arxiv2bib.py does
  - Zenodo DOI -> entry from the Zenodo records API
  - anything else -> stub entry from the screening metadata, marked TODO
Keys look like Better BibTeX's default: <lastname><year><firstword>, e.g. anson2025controlling.
Entries are added as @misc (preprint); confirm venues by hand, as with the rest of the file.
"""
import csv
import json
import os
import re
import sys
import unicodedata
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arxiv2bib import NS, esc, fetch  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # 02-literature/
TABLE = os.path.join(HERE, "extraction-table.csv")
BIB = os.path.join(HERE, "..", "07-thesis", "references.bib")
KNOWN = {"doi:10.18653/v1/2020.findings-emnlp.379": "henry2020"}  # ACL Anthology copy of arXiv 2010.04245
STOP = {"a", "an", "the", "on", "of", "in", "to", "and", "for", "how", "when", "why", "what", "which", "is", "are"}


def ascii_slug(s):
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower())


def make_key(last_name, year, title, taken):
    words = [w for w in re.findall(r"[A-Za-z0-9]+", title) if w.lower() not in STOP]
    base = ascii_slug(last_name) + str(year) + (ascii_slug(words[0]) if words else "")
    key, n = base, 1
    while key in taken:
        n += 1
        key = f"{base}{chr(ord('a') + n - 1)}"
    taken.add(key)
    return key


def zenodo(record_id):
    req = urllib.request.Request(f"https://zenodo.org/api/records/{record_id}", headers={"User-Agent": "thesis-lit-tools/0.1"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)["metadata"]


def entry(key, title, authors, year, extra, comment=None):
    lines = [f"% {comment}"] if comment else []
    lines += [f"@misc{{{key},", f"  title         = {{{{{esc(title)}}}}},", f"  author        = {{{authors}}},",
              f"  year          = {{{year}}},"]
    lines += [f"  {k:<13} = {{{v}}}," for k, v in extra]
    return "\n".join(lines + ["}", ""])


def main(write):
    bib = open(BIB, encoding="utf-8").read()
    taken = set(re.findall(r"@\w+\{([^,]+),", bib))
    by_eprint = {m.group(2): m.group(1) for m in
                 re.finditer(r"@\w+\{(\w+),(?:(?!\n@).)*?eprint\s*=\s*\{([^}]+)\}", bib, re.S)}
    rows = list(csv.DictReader(open(TABLE, encoding="utf-8")))
    arxiv_rows = [r for r in rows if r["key"].startswith("arxiv:") and r["key"][6:] not in by_eprint]
    meta = {}
    if arxiv_rows:
        root = fetch([r["key"][6:] for r in arxiv_rows])
        for e in root.findall("a:entry", NS):
            meta[e.find("a:id", NS).text.split("/abs/")[-1].rsplit("v", 1)[0]] = e

    new = []
    for r in rows:
        k = r["key"]
        if r.get("bibkey"):
            continue
        if k in KNOWN:
            r["bibkey"] = KNOWN[k]
        elif k.startswith("arxiv:") and k[6:] in by_eprint:
            r["bibkey"] = by_eprint[k[6:]]
        elif k.startswith("arxiv:"):
            e = meta.get(k[6:])
            if e is None:
                print(f"!! {k} not found on arXiv; skipped", file=sys.stderr)
                continue
            names = [a.find("a:name", NS).text for a in e.findall("a:author", NS)]
            year = e.find("a:published", NS).text[:4]
            title = e.find("a:title", NS).text
            r["bibkey"] = make_key(names[0].split()[-1], year, title, taken)
            notes = [x.text for x in (e.find("x:comment", NS), e.find("x:journal_ref", NS)) if x is not None]
            extra = [("eprint", k[6:]), ("archivePrefix", "arXiv")]
            if notes:
                extra.append(("note", "arXiv comment: " + esc(" | ".join(notes))))
            new.append(entry(r["bibkey"], title, " and ".join(names), year, extra))
        elif k.startswith("doi:10.5281/zenodo."):
            m = zenodo(k.rsplit(".", 1)[1])
            names = [c["name"] for c in m["creators"]]  # "Last, First"
            year = m["publication_date"][:4]
            r["bibkey"] = make_key(names[0].split(",")[0], year, m["title"], taken)
            new.append(entry(r["bibkey"], m["title"], " and ".join(names), year,
                             [("doi", k[4:]), ("howpublished", "Zenodo preprint (not peer reviewed)")]))
        else:
            r["bibkey"] = make_key("TODO", r["year"], r["title"], taken)
            new.append(entry(r["bibkey"], r["title"], "TODO", r["year"], [("doi", k[4:])],
                             comment=f"TODO: authors/venue unknown; only metadata is the DOI record ({r['first_author']})"))

    print(f"{len(new)} new entries; {sum(1 for r in rows if r.get('bibkey'))}/{len(rows)} rows have a bibkey")
    if not write:
        print("\n".join(new))
        return
    with open(BIB, "a", encoding="utf-8") as f:
        f.write("\n% ---------------------------------------------------------------------------\n"
                "% Extraction-table candidates, added by tools/candidates2bib.py. NOT screening\n"
                "% decisions: being in this file only means the paper can be cited.\n"
                "% ---------------------------------------------------------------------------\n\n")
        f.write("\n".join(new))
    cols = [c for c in rows[0] if c != "bibkey"]
    cols.insert(1, "bibkey")
    with open(TABLE, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main("--write" in sys.argv)

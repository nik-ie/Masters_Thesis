#!/usr/bin/env python3
"""Citation graph of the search corpus, plus a per-paper attribute table for ranking.

Usage: python3 citation_graph.py [--title-match]     (reads ../search/screening.csv)

For every record in screening.csv it asks Semantic Scholar for the paper's reference list,
venue and citation counts (batch API, 500 papers per request, cached under ../search/.cache/
like s2.py). The batch API silently stops filling reference lists after ~10,000 references
per request, so requests are small (50 papers) and split further if they get near that cap.
Edges known from the snowball searches themselves (found_by = snowball-fwd-X / snowball-back-X)
are added too, since those came from Semantic Scholar's per-paper citation lists.
Records with no arXiv id or DOI (~7%) are skipped unless --title-match is given:
then each is looked up by title, one request per paper, which is slow without an S2_API_KEY.

Writes:
  ../search/citation-edges.csv     citing_key, cited_key: one row per citation where BOTH papers
                                   are in the corpus ("who in the corpus cites whom")
  ../search/paper-attributes.csv   one row per corpus paper: venue, venue type, total and
                                   influential citations (Semantic Scholar), how many corpus papers
                                   cite it (cited_by_in_corpus) and how many it cites, seed flag,
                                   screening stage/decision. Sorted by cited_by_in_corpus, then
                                   total citations. Columns for ranking you add yourself
                                   (e.g. venue rank / impact factor) go on the right.

Citation counts are Semantic Scholar's on the day this runs; the date is in the output header row
of the log line printed at the end. Re-running is free (cached) unless you delete .cache/.
"""
import csv
import datetime as dt
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s2  # noqa: E402  (same API client, cache and rate-limit handling)
from merge import SEEDS  # noqa: E402

SEARCH = s2.SEARCH_DIR
FIELDS = ("paperId,externalIds,title,year,venue,publicationVenue,citationCount,"
          "influentialCitationCount,references.paperId")


def post_batch(ids):
    """POST /paper/batch with caching (s2.get only does GET)."""
    url = f"{s2.API}/paper/batch?fields={FIELDS}"
    body = json.dumps({"ids": ids}).encode()
    cpath = os.path.join(s2.CACHE, hashlib.sha1(url.encode() + body).hexdigest() + ".json")
    if os.path.exists(cpath):
        return json.load(open(cpath))
    headers = {"User-Agent": "msc-thesis-lit-search/0.1", "Content-Type": "application/json"}
    if os.environ.get("S2_API_KEY"):
        headers["x-api-key"] = os.environ["S2_API_KEY"]
    for attempt in range(int(os.environ.get("S2_RETRIES", 10))):
        try:
            req = urllib.request.Request(url, data=body, headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=120) as r:
                data = json.load(r)
            os.makedirs(s2.CACHE, exist_ok=True)
            json.dump(data, open(cpath, "w"))
            time.sleep(1.2)
            return data
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504):
                raise
        except (urllib.error.URLError, TimeoutError):
            pass
        wait = min(60, 3 * 2 ** attempt)
        print(f"  rate-limited/transient error; retry in {wait}s", file=sys.stderr)
        time.sleep(wait)
    sys.exit("gave up on batch request")


REF_CAP = 9000  # stay clear of the ~10k nested-reference limit per batch request
# snowball result-file names -> corpus key of that seed (protocol.md section 3)
SEED_KEYS = {"henry2020": "doi:10.18653/v1/2020.findings-emnlp.379", "vit22b": "arxiv:2302.05442",
             "zhai2023": "arxiv:2303.06296", "wortsman2024": "arxiv:2309.14322",
             "imu1": "arxiv:2602.02522", "stability2024": "arxiv:2410.16682"}


def fetch(keys, ids):
    """Batch-fetch metadata for keys, splitting any request whose references hit the cap."""
    papers = post_batch([ids[k] for k in keys])
    total = sum(len((p or {}).get("references") or []) for p in papers)
    if total >= REF_CAP and len(keys) > 1:
        mid = len(keys) // 2
        return fetch(keys[:mid], ids) + fetch(keys[mid:], ids)
    if total >= REF_CAP:
        print(f"  warning: {keys[0]} alone has {total} references; list may be truncated", file=sys.stderr)
    return list(zip(keys, papers))


def s2_id(rec):
    k = rec["key"]
    if "findings-emnlp.379" in k:  # Henry et al. 2020: S2 doesn't resolve the ACL DOI; use its arXiv id
        return "arXiv:2010.04245"
    if k.startswith("arxiv:"):
        return "arXiv:" + k[6:]
    if k.startswith("doi:"):
        return "DOI:" + k[4:]
    return None


def title_match(title):
    os.environ.setdefault("S2_RETRIES", "3")  # give up on a title rather than wait for minutes
    try:
        data = s2.get("paper/search/match", {"query": title, "fields": "paperId"})
    except SystemExit:
        return None
    hits = (data or {}).get("data") or []
    return hits[0]["paperId"] if hits else None


def main(argv):
    recs = list(csv.DictReader(open(os.path.join(SEARCH, "screening.csv"))))
    ids = {}
    for r in recs:
        ids[r["key"]] = s2_id(r)
    untitled = [r for r in recs if ids[r["key"]] is None]
    print(f"{len(recs)} records; {len(untitled)} without arXiv/DOI"
          + (" -> title match" if "--title-match" in argv else " (skipped; --title-match to look up)"), file=sys.stderr)
    if "--title-match" in argv:
        for r in untitled:
            ids[r["key"]] = title_match(r["title"])  # bare S2 paperId, or None if no match

    keys = [k for k in ids if ids[k]]
    meta = {}
    for i in range(0, len(keys), 50):
        if i % 500 == 0:
            print(f"  papers {i}-{min(i + 500, len(keys))} of {len(keys)}", file=sys.stderr)
        for k, p in fetch(keys[i:i + 50], ids):
            if p:
                meta[k] = p

    by_pid = {p["paperId"]: k for k, p in meta.items()}
    edges = {(k, by_pid[ref["paperId"]])
             for k, p in meta.items()
             for ref in (p.get("references") or [])
             if ref.get("paperId") in by_pid and by_pid[ref["paperId"]] != k}
    for r in recs:  # snowball provenance: forward = paper cites the seed, backward = seed cites paper
        for src in r["found_by"].split(";"):
            m = re.match(r"snowball-(fwd|back)-(\w+)$", src)
            if m and m.group(2) in SEED_KEYS and SEED_KEYS[m.group(2)] != r["key"]:
                seed = SEED_KEYS[m.group(2)]
                edges.add((r["key"], seed) if m.group(1) == "fwd" else (seed, r["key"]))
    edges = sorted(edges)
    cited_by, cites = {}, {}
    for a, b in edges:
        cites[a] = cites.get(a, 0) + 1
        cited_by[b] = cited_by.get(b, 0) + 1

    with open(os.path.join(SEARCH, "citation-edges.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["citing_key", "cited_key"])
        w.writerows(edges)

    rows = []
    for r in recs:
        k, p = r["key"], meta.get(r["key"], {})
        pv = p.get("publicationVenue") or {}
        rows.append({
            "key": k,
            "title": r["title"],
            "first_author": r["first_author"],
            "year": r["year"],
            "is_seed": "SEED" if any(sd in k for sd in SEEDS) or "findings-emnlp.379" in k else "",  # as merge.py
            "venue": pv.get("name") or p.get("venue") or r["venue"],
            "venue_type": pv.get("type") or "",
            "citations_s2": p.get("citationCount", ""),
            "influential_citations_s2": p.get("influentialCitationCount", ""),
            "cited_by_in_corpus": cited_by.get(k, 0),
            "cites_in_corpus": cites.get(k, 0),
            "n_references_s2": len(p.get("references") or []) if p else "",
            "found_on_s2": "yes" if p else "no",
            "auto_stage": r["auto_stage"],
            "ai_proposal": r["ai_proposal"],
            "decision": r["decision"],
            "venue_rank": "",  # yours: e.g. CORE rank / journal impact factor, if you use it
        })
    rows.sort(key=lambda x: (-x["cited_by_in_corpus"], -int(x["citations_s2"] or 0)))
    with open(os.path.join(SEARCH, "paper-attributes.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    found = sum(1 for r in rows if r["found_on_s2"] == "yes")
    connected = len({k for e in edges for k in e})
    print(f"{dt.date.today()}: {found}/{len(rows)} papers found on Semantic Scholar; "
          f"{len(edges)} in-corpus citations; {connected} papers have at least one.")


if __name__ == "__main__":
    main(sys.argv[1:])

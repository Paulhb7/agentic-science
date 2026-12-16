"""Advisory prior-art search on OpenAlex, arXiv and Crossref (no API keys).

Never a hard failure: network problems and matches are reported as information or warnings.
The goal is to point the author and the reviewers at works that may already contain the result.
"""

from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from typing import Callable

from .model import Result

USER_AGENT = "NAME-registry-checker/0.1 (advisory prior-art search)"
TIMEOUT_S = 8
WARN_SIMILARITY = 0.6
SHOW_SIMILARITY = 0.35

STOPWORDS = set("""
a an and are as at be by for from has have in into is it its of on or that the this to was were with
we our using via new candidate evidence detection discovery study analysis based between than not
""".split())


def tokens(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-z0-9]+", (text or "").lower()) if len(t) > 2 and t not in STOPWORDS}


def similarity(a: str, b: str) -> float:
    """Dice coefficient on significant words: 1.0 for the same words, 0.0 for nothing in common."""
    ta, tb = tokens(a), tokens(b)
    if not ta or not tb:
        return 0.0
    return 2 * len(ta & tb) / (len(ta) + len(tb))


def http_get(url: str, timeout: float = TIMEOUT_S) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json, application/atom+xml"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 - fixed https hosts below
        return resp.read(2_000_000)


# Each source returns a list of {source, title, url, year}.

def search_openalex(query: str, doi: str | None, get: Callable) -> list[dict]:
    hits = []
    urls = [f"https://api.openalex.org/works?per-page=5&select=id,doi,title,publication_year&search={urllib.parse.quote(query)}"]
    if doi:
        urls.insert(0, f"https://api.openalex.org/works/doi:{urllib.parse.quote(doi)}?select=id,doi,title,publication_year")
    for url in urls:
        data = json.loads(get(url))
        for w in data.get("results", [data] if "title" in data else []):
            hits.append({"source": "OpenAlex", "title": w.get("title") or "", "url": w.get("doi") or w.get("id"),
                         "year": w.get("publication_year")})
    return hits


def search_arxiv(query: str, arxiv_id: str | None, get: Callable) -> list[dict]:
    words = sorted(tokens(query), key=len, reverse=True)[:6]
    if arxiv_id:
        url = f"https://export.arxiv.org/api/query?id_list={urllib.parse.quote(arxiv_id)}"
    elif words:
        q = " AND ".join(f"all:{w}" for w in words)
        url = f"https://export.arxiv.org/api/query?max_results=5&search_query={urllib.parse.quote(q)}"
    else:
        return []
    root = ET.fromstring(get(url))
    ns = {"a": "http://www.w3.org/2005/Atom"}
    hits = []
    for entry in root.findall("a:entry", ns):
        title = " ".join((entry.findtext("a:title", "", ns) or "").split())
        published = entry.findtext("a:published", "", ns) or ""
        hits.append({"source": "arXiv", "title": title, "url": entry.findtext("a:id", "", ns),
                     "year": int(published[:4]) if published[:4].isdigit() else None})
    return hits


def search_crossref(query: str, doi: str | None, get: Callable) -> list[dict]:
    if doi:
        url = f"https://api.crossref.org/works/{urllib.parse.quote(doi)}"
        items = [json.loads(get(url)).get("message", {})]
    else:
        url = f"https://api.crossref.org/works?rows=5&select=DOI,title,issued&query.bibliographic={urllib.parse.quote(query)}"
        items = json.loads(get(url)).get("message", {}).get("items", [])
    hits = []
    for it in items:
        title = (it.get("title") or [""])[0]
        parts = (it.get("issued") or {}).get("date-parts") or [[None]]
        hits.append({"source": "Crossref", "title": title, "url": f"https://doi.org/{it.get('DOI')}" if it.get("DOI") else "",
                     "year": parts[0][0] if parts and parts[0] else None})
    return hits


SOURCES = [("OpenAlex", search_openalex), ("arXiv", search_arxiv), ("Crossref", search_crossref)]


def _norm_url(u: str) -> str:
    u = (u or "").lower().strip().rstrip("/")
    u = re.sub(r"^https?://(dx\.)?doi\.org/", "doi:", u)
    u = re.sub(r"^https?://(export\.)?arxiv\.org/abs/", "arxiv:", u)
    return re.sub(r"v\d+$", "", u)


def search(meta: dict, get: Callable = http_get) -> dict:
    """Run all sources; return {hits: [...], errors: [...]} with hits sorted by similarity."""
    title = meta.get("title") or ""
    claim = meta.get("claim") or ""
    ids = meta.get("external_ids") or {}
    query = title
    hits, errors = [], []
    for name, fn in SOURCES:
        try:
            ident = ids.get("arxiv") if name == "arXiv" else ids.get("doi")
            hits.extend(fn(query, ident, get))
        except Exception as exc:  # network, HTTP, parsing: all advisory
            errors.append(f"{name}: {type(exc).__name__}: {str(exc)[:120]}")
    cited = {_norm_url(x.get("url", "")) for x in (meta.get("prior_art") or {}).get("related") or [] if isinstance(x, dict)}
    seen = set()
    unique = []
    for h in hits:
        key = _norm_url(h.get("url") or "") or h["title"].lower()
        if key in seen or not h.get("title"):
            continue
        seen.add(key)
        h["similarity"] = round(max(similarity(title, h["title"]), similarity(claim, h["title"])), 2)
        h["cited"] = _norm_url(h.get("url") or "") in cited
        unique.append(h)
    unique.sort(key=lambda h: h["similarity"], reverse=True)
    return {"hits": unique, "errors": errors}


def check_prior_art(meta: dict, r: Result, get: Callable = http_get) -> dict:
    found = search(meta, get)
    shown = [h for h in found["hits"] if h["similarity"] >= SHOW_SIMILARITY][:5]
    close = [h for h in shown if h["similarity"] >= WARN_SIMILARITY and not h["cited"]]

    def fmt(h):
        year = f", {h['year']}" if h.get("year") else ""
        mark = ", already cited" if h["cited"] else ""
        return f"'{h['title'][:120]}' ({h['source']}{year}, similarity {h['similarity']}{mark}) {h.get('url') or ''}".strip()

    if close:
        r.add("prior-art", False, "Possibly the same result already published. Read these and list them in "
                                  "prior_art.related (relation: same, related, refutes or extends): "
                                  + " | ".join(fmt(h) for h in close), "warning", group="advisory")
    elif shown:
        r.add("prior-art", True, "Related works found (advisory): " + " | ".join(fmt(h) for h in shown), group="advisory")
    elif found["errors"] and len(found["errors"]) == len(SOURCES):
        r.add("prior-art", True, "Prior-art search skipped: no source reachable (" + "; ".join(found["errors"]) + ").",
              group="advisory")
    else:
        r.add("prior-art", True, "No closely related works found on OpenAlex, arXiv or Crossref (advisory; "
                                 "this does not replace your own search).", group="advisory")
    return found

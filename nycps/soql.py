"""Tiny NYC Open Data (Socrata SoQL) client. No API key needed for small queries.

Big group-by queries can time out on the city's side. Two habits help:
query one borough at a time, and retry, because the city caches a query it has started.
"""
import json, time, urllib.parse, urllib.request

BASE = "https://data.cityofnewyork.us/resource/{id}.json"
BOROUGHS = ["MANHATTAN", "BRONX", "BROOKLYN", "QUEENS", "STATEN ISLAND"]


def url(dataset: str, **params) -> str:
    q = {("$" + k if not k.startswith("$") else k): v for k, v in params.items() if v is not None}
    return BASE.format(id=dataset) + "?" + urllib.parse.urlencode(q, safe="(),'*:<>=")


def get(dataset: str, retries: int = 3, timeout: int = 120, **params) -> list[dict]:
    u, last = url(dataset, **params), None
    for i in range(retries):
        try:
            with urllib.request.urlopen(u, timeout=timeout) as r:
                return json.load(r)
        except Exception as e:  # network or city-side timeout
            last = e
            time.sleep(2 * (i + 1))
    raise RuntimeError(f"SoQL query failed after {retries} tries: {u}") from last


def by_borough(dataset: str, field: str, where: str, **params) -> dict[str, list[dict]]:
    """Run the same query once per borough and return {borough: rows}."""
    out = {}
    for b in BOROUGHS:
        w = f"{field}='{b}'" + (f" AND {where}" if where else "")
        out[b] = get(dataset, where=w, **params)
    return out

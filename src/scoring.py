"""Deterministic symbolic scoring; no ephemeris or predictive probability."""
import json
import math
from functools import lru_cache
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOMAINS = ("work", "finance", "relationship", "social", "wellbeing")


@lru_cache(maxsize=16)
def _load_cached(name):
    return json.loads((ROOT / "knowledge_base" / (name + ".json")).read_text(encoding="utf-8"))


def load(name):
    # Return an isolated copy so callers cannot mutate shared rules.
    return deepcopy(_load_cached(name))


def score(events, *, birth_time_known=True):
    cfg = load("scoring_config")
    planets = {p["id"]: p for p in load("planets")["planets"]}
    houses = {h["id"]: h["domain_weights"] for h in load("houses")["houses"]}
    unique = {}
    for e in events:
        t, n, a = e["transit_id"], e["natal_id"], e["aspect_id"]
        if t not in planets or n not in cfg["natal_weight"] or a not in cfg["aspect_channels"]:
            raise ValueError("unknown transit, natal point or aspect")
        s = e["strength"]
        if isinstance(s, bool) or not isinstance(s, (int, float)) or not math.isfinite(s) or not 0 <= s <= 1:
            raise ValueError("strength must be finite and in [0,1]")
        if not birth_time_known and (n in ("asc", "mc") or e.get("uncertain", False)):
            continue
        if e.get("uncertain", False) or s == 0:
            continue
        key = f"{t}.{n}.{a}"
        nh, th = e.get("natal_house"), e.get("transit_house")
        if not birth_time_known:
            nh = th = None
        if any(h is not None and (type(h) is not int or h not in houses) for h in (nh, th)):
            raise ValueError("invalid house")
        layer = planets[t]["layer"]
        channels = cfg["pair_aspect_overrides"].get(key, cfg["aspect_channels"][a])
        strength = cfg["layer_weight"][layer] * cfg["natal_weight"][n] * s
        maps = {"transit": planets[t]["domain_weights"],
                "natal": planets[n]["domain_weights"] if n in planets else cfg["angle_domains"][n]}
        if nh is not None:
            maps["natal_house"] = houses[nh]
        if th is not None:
            maps["transit_house"] = houses[th]
        denom = sum(cfg["domain_blend"][k] for k in maps)
        weights = {d: sum(cfg["domain_blend"][k]*v[d] for k,v in maps.items())/(5*denom) for d in DOMAINS}
        row = {"id": key, "layer": layer, "importance": strength,
               "support": {d: strength*weights[d]*channels[0] for d in DOMAINS},
               "challenge": {d: strength*weights[d]*channels[1] for d in DOMAINS}}
        # Repeated sampling of same transit pair/aspect counts once.
        # Deterministic tie-break even when house information differs.
        order = (s, json.dumps(row, sort_keys=True))
        if key not in unique or order > unique[key][0]:
            unique[key] = (order, row)
    rows = [v[1] for v in unique.values()]
    def rank(r):
        return (-r["importance"], r["id"])
    rows.sort(key=rank)
    selected = []
    for layer in ("daily", "near", "long"):
        selected.extend([r for r in rows if r["layer"] == layer][:cfg["max_events_per_layer"]])
    selected.sort(key=rank)
    def index(total):
        return round(100 * (1 - math.exp(-total / cfg["saturation_k"])), 1)
    result = {}
    for d in DOMAINS:
        result[d] = {c: index(sum(r[c][d] for r in selected)) for c in ("support","challenge")}
    overall = {c: round(sum(result[d][c] for d in DOMAINS)/len(DOMAINS),1) for c in ("support","challenge")}
    return {"version":cfg["version"], "status":"ok" if selected else "no_events",
            "birth_time_known":birth_time_known, "domains":result, "overall":overall,
            "highlights":[r["id"] for r in selected[:cfg["highlight_count"]]],
            "selected_event_ids":[r["id"] for r in selected], "eligible_count":len(rows), "contributions":selected}

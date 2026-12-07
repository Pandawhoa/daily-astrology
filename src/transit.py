"""Hourly sampled prototype, not exact event solver."""
from datetime import timedelta
from src.ephemeris import BODIES, signed_delta
from src.natal_chart import day_bounds, house
from src.scoring import load

def strength(t,n,angle,orb):
    return max(0.0,1-abs(abs(signed_delta(t,n))-angle)/orb)

def daily_events(engine, chart, day, zone):
    start,end=day_bounds(day,zone)
    aspects=load("aspects")["aspects"]
    best={}
    instant=start
    while instant<end:
        for t in BODIES:
            lon=engine.longitude(t,instant)
            for n,nlon in chart["points"].items():
                for a in aspects:
                    s=strength(lon,nlon,a["angle"],a["orb"])
                    key=(t,n,a["id"])
                    if s<=0 or (key in best and best[key]["strength"]>=s):
                        continue
                    asc=chart["points"].get("asc")
                    best[key]={"transit_id":t,"natal_id":n,"aspect_id":a["id"],
                               "strength":s,"sample_utc":instant.isoformat(),
                               "natal_house":chart["houses"].get(n),
                               "transit_house":house(lon,asc) if asc is not None else None}
        instant+=timedelta(hours=1)
    return [best[k] for k in sorted(best)]

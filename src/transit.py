"""Sampled transit detection; unknown birth time uses minimum sampled strength."""
from datetime import timedelta
from functools import lru_cache
from src.ephemeris import BODIES, signed_delta
from src.natal_chart import day_bounds, house
from src.scoring import load

def strength(t,n,angle,orb):
    return max(0.0,1-abs(abs(signed_delta(t,n))-angle)/orb)

def exact_crossings(engine, body, natal_lon, angle, start, end):
    """Bracket signed longitude crossings on a 15-minute grid; refine to one second."""
    targets={(natal_lon+angle)%360,(natal_lon-angle)%360}
    hits=[]
    left=start
    while left<end:
        right=min(left+timedelta(minutes=15),end)
        for target in sorted(targets):
            f=lambda t: signed_delta(engine.longitude(body,t),target)
            lo,hi=left,right
            a,b=f(lo),f(hi)
            if abs(a)<1e-9 and abs(b)>=1e-9:
                hits.append(lo)
            elif a*b<0 and abs(a-b)<180:
                while (hi-lo).total_seconds()>1:
                    mid=lo+(hi-lo)/2
                    c=f(mid)
                    if a*c<=0:
                        hi=mid
                    else:
                        lo,a=mid,c
                hits.append(lo+(hi-lo)/2)
        left=right
    result=[]
    for t in sorted(hits):
        if t<end and (not result or (t-result[-1]).total_seconds()>2):
            result.append(t)
    return result

def motion(engine, body, instant):
    dt=timedelta(minutes=5)
    speed=signed_delta(engine.longitude(body,instant+dt),engine.longitude(body,instant-dt))*144
    return speed, "stationary" if abs(speed)<0.001 else ("retrograde" if speed<0 else "direct")

def daily_events(engine, chart, day, zone):
    # Request-local memoization only; never retain natal-derived timestamps across requests.
    original=engine
    class LocalEngine:
        @staticmethod
        @lru_cache(maxsize=8192)
        def longitude(body, instant):
            return original.longitude(body, instant)
    return _daily_events(LocalEngine(), chart, day, zone)


def _daily_events(engine, chart, day, zone):
    start,end=day_bounds(day,zone)
    aspects=load("aspects")["aspects"]
    best={}
    known=chart.get("birth_time_known",True)
    targets={n:[v] for n,v in chart["points"].items()} if known else chart["birth_samples"]
    instant=start
    while instant<end:
        for t in BODIES:
            lon=engine.longitude(t,instant)
            for n,nlons in targets.items():
                for a in aspects:
                    s=min(strength(lon,v,a["angle"],a["orb"]) for v in nlons)
                    # Conservative buffer for half-hour natal sampling, not a rigorous bound.
                    if not known:
                        s=max(0,s-0.25/a["orb"])
                    key=(t,n,a["id"])
                    if s<=0 or (key in best and best[key]["strength"]>=s):
                        continue
                    asc=chart["points"].get("asc")
                    best[key]={"transit_id":t,"natal_id":n,"aspect_id":a["id"],
                               "strength":s,"sample_utc":instant.isoformat(),
                               "natal_house":chart["houses"].get(n),
                               "transit_house":house(lon,asc) if asc is not None else None}
        instant+=timedelta(minutes=15)
    # Exact events are only meaningful when natal longitude is known.
    from datetime import datetime
    for key,row in best.items():
        t,n,aid=key
        instant=datetime.fromisoformat(row["sample_utc"])
        a=next(a for a in aspects if a["id"]==aid)
        hits=exact_crossings(engine,t,targets[n][0],a["angle"],start,end) if known else []
        row["exact_utc"]=[v.isoformat() for v in hits]
        if hits:
            instant=hits[0]
            row["strength"]=1.0
            row["sample_utc"]=instant.isoformat()
            asc=chart["points"].get("asc")
            row["transit_house"]=house(engine.longitude(t,instant),asc) if asc is not None else None
        speed,state=motion(engine,t,instant)
        row["speed_deg_per_day"]=speed
        row["motion"]=state
        if known:
            if hits:
                row["phase"]="exact"
            else:
                dt=timedelta(minutes=5)
                before=strength(engine.longitude(t,instant-dt),targets[n][0],a["angle"],a["orb"])
                after=strength(engine.longitude(t,instant+dt),targets[n][0],a["angle"],a["orb"])
                row["phase"]="applying" if after-before>1e-7 else ("separating" if before-after>1e-7 else "indeterminate")
        else:
            row["phase"]="unknown"
    return [best[k] for k in sorted(best)]

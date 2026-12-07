"""Local civil time and whole-sign natal chart."""
from datetime import datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo
from src.ephemeris import BODIES, normalize

def utc_local(naive, zone, fold=None):
    if naive.tzinfo is not None:
        raise ValueError("expected local naive datetime")
    z=ZoneInfo(zone)
    valid={}
    for f in (0,1):
        u=naive.replace(tzinfo=z,fold=f).astimezone(timezone.utc)
        if u.astimezone(z).replace(tzinfo=None)==naive:
            valid[f]=u
    if not valid:
        raise ValueError("nonexistent local time")
    if len(set(valid.values()))>1 and fold is None:
        raise ValueError("ambiguous local time; choose fold")
    if fold is not None and fold not in valid:
        raise ValueError("invalid fold")
    return valid[fold] if fold is not None else next(iter(valid.values()))

def day_bounds(day,zone):
    return utc_local(datetime.combine(day,time.min),zone),utc_local(datetime.combine(day+timedelta(days=1),time.min),zone)

def house(longitude,asc):
    return (int(normalize(longitude)//30)-int(normalize(asc)//30))%12+1

def natal(engine,local_birth,zone,latitude,longitude,fold=None):
    instant=utc_local(local_birth,zone,fold)
    points={b:engine.longitude(b,instant) for b in BODIES}
    points.update(engine.angles(instant,latitude,longitude))
    return {"points":points,"houses":{b:house(v,points["asc"]) for b,v in points.items()},"birth_time_known":True}

def natal_unknown(engine, birth_day, zone):
    """Sample the entire local birth date; no assumed birth hour or angles."""
    start,end=day_bounds(birth_day,zone)
    samples={b:[] for b in BODIES}
    instant=start
    while instant<end:
        for b in BODIES:
            samples[b].append(engine.longitude(b,instant))
        instant+=timedelta(minutes=30)
    for b in BODIES:
        samples[b].append(engine.longitude(b,end-timedelta(microseconds=1)))
    return {"points":{},"birth_samples":samples,"houses":{},"birth_time_known":False}

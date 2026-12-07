"""Display-only symbolic ratings and weekly aggregation; not probabilities."""
from datetime import date, datetime, timedelta
from statistics import mean
from src.scoring import DOMAINS
from src.natal_chart import natal, natal_unknown
from src.transit import daily_events
from src.interpretation import generate

def flowers(pair, available=True):
    if not available:
        return None
    delta=round(pair["support"]-pair["challenge"], 6)
    return 1 if delta < -20 else 2 if delta < -7 else 3 if delta <= 7 else 4 if delta <= 20 else 5

def ratings(scores):
    valid=scores["status"]!="no_events"
    return {"overall":flowers(scores["overall"],valid),
            "domains":{d:flowers(scores["domains"][d],valid and any(scores["domains"][d].values())) for d in DOMAINS}}

def week_bounds(day):
    start=day-timedelta(days=day.weekday())
    return start,start+timedelta(days=6)

def weekly_report(engine,local_birth,birth_zone,latitude,longitude,day,report_zone,*,fold=None):
    start,end=week_bounds(day)
    birthday=local_birth.date() if isinstance(local_birth,datetime) else local_birth
    days=[start+timedelta(days=i) for i in range(7)]
    days=[d for d in days if d>=birthday and 1900<=d.year<=2099]
    known=isinstance(local_birth,datetime)
    chart=natal(engine,local_birth,birth_zone,latitude,longitude,fold) if known else natal_unknown(engine,local_birth,birth_zone)
    reports=[]
    unique={}
    for d in days:
        events=daily_events(engine,chart,d,report_zone)
        daily=generate(events,birth_time_known=known)
        reports.append((d,daily["scores"]))
        for e in events:
            key=(e["transit_id"],e["natal_id"],e["aspect_id"])
            if key not in unique or e["strength"]>unique[key]["strength"]:
                unique[key]=dict(e,date=d.isoformat())
    # Weekly interpretation selects strongest occurrence of each distinct aspect.
    result=generate(list(unique.values()),birth_time_known=known)
    selected_scores=result["scores"]
    valid=[s for _,s in reports if s["status"]!="no_events"]
    def average(pairs):
        return {c:round(mean(p[c] for p in pairs),1) if pairs else 0 for c in ("support","challenge")}
    result["scores"]={**selected_scores,"overall":average([s["overall"] for s in valid]),
        "domains":{k:average([s["domains"][k] for s in valid]) for k in DOMAINS},
        "status":"ok" if valid else "no_events"}
    result["date"]=day.isoformat()
    result["week_start"]=start.isoformat()
    result["week_end"]=end.isoformat()
    result["days_covered"]=len(days)
    result["astronomical_events"]=list(unique.values())
    result["limitations"].append("週指數為有有效星象日期的每日雙指數平均；文字依整週各相位最強代表事件選取，不是七日文章拼接。")
    result["limitations"].append("週運勢採每日15分鐘取樣；代表事件不保證涵蓋所有短暫相位。")
    if len(days)<7:
        result["limitations"].append("本週部分日期在出生日前或支援年份外，未納入。")
    ranked=[(d,s["overall"]["support"]-s["overall"]["challenge"]) for d,s in reports if s["status"]!="no_events"]
    if len(ranked)>1:
        best=max(ranked,key=lambda x:x[1]); worst=min(ranked,key=lambda x:x[1])
        if best[1]-worst[1]>=7:
            result["week_days"]={"best":best[0].isoformat(),"caution":worst[0].isoformat()}
    # Do not present a day-specific phrase as a prediction for the entire week.
    for p in [result["report"]["overall"],result["report"]["reflection"],result["report"]["caution"],*result["report"]["domains"].values()]:
        p["text"]=p["text"].replace("今天","這週").replace("今日","本週")
    return result

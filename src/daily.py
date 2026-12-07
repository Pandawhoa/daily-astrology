"""Experimental daily report integration with optional birth time."""
from datetime import datetime
from src.natal_chart import natal,natal_unknown
from src.transit import daily_events
from src.interpretation import generate

def daily_report(engine,local_birth,birth_zone,latitude,longitude,day,report_zone,*,fold=None,provider=None):
    known=isinstance(local_birth,datetime)
    chart=natal(engine,local_birth,birth_zone,latitude,longitude,fold) if known else natal_unknown(engine,local_birth,birth_zone)
    events=daily_events(engine,chart,day,report_zone)
    result=generate(events,birth_time_known=known,provider=provider)
    result["date"]=day.isoformat()
    result["ephemeris"]=engine.name
    result["limitations"].append("行運採15分鐘取樣，非精確相位時間；星曆精度僅經初步抽樣驗證。")
    if not known:
        result["limitations"].append("出生日期全日每30分鐘取樣，採最低相位強度及0.25度緩衝；仍非連續時間的嚴格保證。")
    result["astronomical_events"]=events
    return result

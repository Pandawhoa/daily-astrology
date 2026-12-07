"""Experimental integration for known birth time only."""
from src.natal_chart import natal
from src.transit import daily_events
from src.interpretation import generate

def daily_report(engine,local_birth,birth_zone,latitude,longitude,day,report_zone,*,fold=None,provider=None):
    chart=natal(engine,local_birth,birth_zone,latitude,longitude,fold)
    events=daily_events(engine,chart,day,report_zone)
    result=generate(events,provider=provider)
    result["date"]=day.isoformat()
    result["ephemeris"]=engine.name
    result["limitations"].append("星曆原型尚未完成外部精度比對；行運為逐時取樣，非精確相位時間。")
    return result

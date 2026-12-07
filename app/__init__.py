from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
import math
from flask import Flask, render_template, request
from src.daily import daily_report
from src.weekly import weekly_report, ratings, week_bounds
from src.ephemeris import AstronomyEngine
from src.locations import CITIES
from src.scoring import load
from src.ai_provider import configured_provider
from app.security import install

DOMAINS = {"work":"工作事業","finance":"財務資源","relationship":"感情關係","social":"人際溝通","wellbeing":"身心生活"}

def create_app(engine_factory=AstronomyEngine):
    app=Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"]=8192
    install(app)
    provider=configured_provider() if app.config['PRIVATE_MODE'] else None
    @app.get('/health')
    def health():
        return 'ok'
    @app.after_request
    def privacy(response):
        if request.endpoint=="static" and not app.config["PRIVATE_MODE"] and response.status_code in (200,304):
            response.headers["Cache-Control"]="public, max-age=86400"
        else:
            response.headers["Cache-Control"]="no-store"
        response.headers["X-Content-Type-Options"]="nosniff"
        response.headers["Referrer-Policy"]="no-referrer"
        return response

    names={p["id"]:p["name"] for p in load("planets")["planets"]}
    names.update({"asc":"上升點","mc":"天頂"})
    aspects={a["id"]:a["name"] for a in load("aspects")["aspects"]}
    @app.template_filter("event_name")
    def event_name(key):
        t,n,a=key.split(".")
        return f"行運{names[t]}・{aspects[a]}・本命{names[n]}"
    @app.template_filter("local_time")
    def local_time(stamp,zone):
        return datetime.fromisoformat(stamp).astimezone(ZoneInfo(zone)).strftime("%Y-%m-%d %H:%M:%S %z")
    @app.route("/",methods=["GET","POST"])
    def index():
        result=None
        error=None
        values=request.form.to_dict() if request.method=="POST" else {}
        today=datetime.now(ZoneInfo('Asia/Taipei')).date().isoformat()
        if request.method=="POST":
            try:
                birth=date.fromisoformat(values["birth_date"])
                target=date.fromisoformat(values["report_date"])
                rzone=values["report_zone"].strip()
                today=datetime.now(ZoneInfo(rzone)).date().isoformat()
                nav=values.get("nav","")
                weekly=values.get("view")=="week"
                if nav=="prev": target-=timedelta(days=7 if weekly else 1)
                elif nav=="next": target+=timedelta(days=7 if weekly else 1)
                elif nav=="today": target=date.fromisoformat(today); weekly=False
                elif nav=="week": weekly=True
                elif nav=="day": weekly=False
                values["report_date"]=target.isoformat()
                values["view"]="week" if weekly else "day"
                if not 1900<=birth.year<=2099 or not 1900<=target.year<=2099 or target<birth:
                    raise ValueError("日期範圍須為1900至2099年，報告日期不得早於出生日期。")
                known=values.get("unknown")!="1"
                local=datetime.fromisoformat(birth.isoformat()+"T"+values["birth_time"]) if known else birth
                city=values.get("city","")
                if city in CITIES:
                    _,lat,lon,bzone=CITIES[city]
                elif city=="manual":
                    bzone=values["birth_zone"].strip()
                    lat=float(values["latitude"]) if known else None
                    lon=float(values["longitude"]) if known else None
                else:
                    raise ValueError("請選擇出生城市或手動輸入。")
                rzone=values["report_zone"].strip()
                ZoneInfo(bzone)
                ZoneInfo(rzone)
                if known and (not math.isfinite(lat) or not math.isfinite(lon) or abs(lat)>66 or abs(lon)>180):
                    raise ValueError("經緯度超出目前支援範圍（緯度±66度、經度±180度）。")
                fold=values.get("fold","")
                if fold not in ("","0","1"):
                    raise ValueError("不正確的重複時間選項。")
                args=(engine_factory(),local,bzone,lat,lon,target,rzone)
                if weekly:
                    result=weekly_report(*args,fold=int(fold) if fold else None)
                else:
                    result=daily_report(*args,fold=int(fold) if fold else None,provider=provider if values.get('use_ai')=='1' and not nav else None)
                result['ratings']=ratings(result['scores'])
                step=7 if weekly else 1
                result['can_prev']=target-timedelta(days=step)>=max(birth,date(1900,1,1))
                result['can_next']=target+timedelta(days=step)<=date(2099,12,31)
                result['can_today']=date.fromisoformat(today)>=birth
            except (ValueError,KeyError,ZoneInfoNotFoundError,OverflowError):
                error="無法計算：請檢查日期、時間、時區及經緯度；如遇日光節約時間重複時刻，請指定第一次或第二次。"
            except Exception:
                error="計算暫時失敗，請確認本機相依套件已安裝。"
        return render_template("index.html",cities=CITIES,domains=DOMAINS,result=result,error=error,values=values,today=today,ai_available=provider is not None)
    return app

if __name__=="__main__":
    create_app().run(host="127.0.0.1",port=8000,debug=False)

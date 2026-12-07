"""Provider-neutral report generation. Numeric scores and evidence are never AI-owned."""
import json
from src.scoring import score, load, DOMAINS
from src.plain_language import focus, guidance, overview, reminder

DISCLAIMER = "僅供占星娛樂與自我探索，非科學預測或重大決策依據。"
PROMPT = """你是臺灣繁體中文占星指南編輯。僅使用輸入的星象規則、分數及生活領域。
不要自行計算或補造星象，不宣稱必然發生的事件，不提供醫療或投資決策。
每段含非空文字 text 及 event_ids；只能引用該段允許的識別碼。
沒有有效依據時只提供一般反思，event_ids 為空。不要重寫分數。避免抽象填充句及重複內容；reflection 改為具體的一句今日提醒。
回傳純 JSON，欄位為 title、overall、domains（五領域）、action、caution、reflection。
title 為字串，其餘各段為 text 與 event_ids 物件。"""

def prepare(events, *, birth_time_known=True):
    scores = score(events, birth_time_known=birth_time_known)
    rules = {r["id"]:r for name in ("transit_rules","angle_rules") for r in load(name)["rules"]}
    evidence = [rules[k] for k in scores["selected_event_ids"]]
    # Rank citations using the actual pre-saturation contributions, including houses.
    contributions=scores["contributions"]
    allowed={}
    for d in DOMAINS:
        ranked=sorted(contributions,key=lambda r:(-(r["support"][d]+r["challenge"][d]),r["id"]))
        allowed[d]=[r["id"] for r in ranked if r["support"][d]+r["challenge"][d]>0]

    return {"scores":scores,"evidence":evidence,"domain_allowed":allowed}

def paragraph(text, ids=()):
    return {"text":text,"event_ids":list(ids)}

def fallback(context):
    rules = {r["id"]:r for r in context["evidence"]}
    contributions=context["scores"]["contributions"]
    highlights = context["scores"]["highlights"]
    if highlights:
        r = rules[highlights[0]]
        overall = paragraph(overview(r),[r["id"]])
        def strongest(channel):
            return rules[sorted(contributions,key=lambda v:(-sum(v[channel].values()),v["id"]))[0]["id"]]
        good,bad=strongest("support"),strongest("challenge")
        action = paragraph("試著"+focus(good)[0]+"，並選擇一個今天能完成的小步驟。",[good["id"]])
        caution = paragraph("留意是否"+focus(bad)[1]+"。遇到重要決定時，先確認實際情況再行動。",[bad["id"]])
        reflection = paragraph(reminder(bad),[bad["id"]])
    else:
        overall = paragraph("目前沒有可用的有效相位資料，可依實際生活安排今日節奏。")
        action = paragraph("選擇一件可完成的小事。")
        caution = paragraph("不要將資料不足解讀為壞運。")
        reflection = paragraph("沒有足夠星象資料，不必勉強從中找出特別的提醒。")
    domains = {}
    for d in DOMAINS:
        ids = context["domain_allowed"][d]
        if ids:
            rows=[v for v in contributions if v["id"] in ids]
            good=rules[sorted(rows,key=lambda v:(-v["support"][d],v["id"]))[0]["id"]]
            bad=rules[sorted(rows,key=lambda v:(-v["challenge"][d],v["id"]))[0]["id"]]
            cited=list(dict.fromkeys([good["id"],bad["id"]]))
            domains[d] = paragraph(guidance(good,bad,d),cited)
        else:
            domains[d] = paragraph("此領域沒有足夠的專屬星象依據，可依實際情況安排。")
    return {"title":focus(r)[0] if highlights else "依自己的節奏安排今天","overall":overall,"domains":domains,"action":action,"caution":caution,"reflection":reflection}

def validate(report, context):
    fields = {"title","overall","domains","action","caution","reflection"}
    if not isinstance(report,dict) or set(report)!=fields:
        raise ValueError("invalid report fields")
    if not isinstance(report["title"],str) or not 1<=len(report["title"].strip())<=60:
        raise ValueError("invalid title")
    all_ids = set(context["scores"]["selected_event_ids"])
    def check(p, allowed):
        if not isinstance(p,dict) or set(p)!={"text","event_ids"}:
            raise ValueError("invalid paragraph")
        if not isinstance(p["text"],str) or not 1<=len(p["text"].strip())<=500:
            raise ValueError("invalid text")
        ids=p["event_ids"]
        if not isinstance(ids,list) or any(not isinstance(i,str) for i in ids) or len(ids)!=len(set(ids)) or not set(ids)<=set(allowed):
            raise ValueError("invalid evidence IDs")
        if allowed and not ids:
            raise ValueError("missing evidence")
    for k in ("overall","action","caution","reflection"):
        check(report[k],all_ids)
    if not isinstance(report["domains"],dict) or set(report["domains"])!=set(DOMAINS):
        raise ValueError("invalid domains")
    for d in DOMAINS:
        check(report["domains"][d],context["domain_allowed"][d])
    return report

def generate(events, *, birth_time_known=True, provider=None):
    context = prepare(events,birth_time_known=birth_time_known)
    mode = "template"
    if provider is not None and context["evidence"]:
        try:
            raw = provider(PROMPT,json.dumps(context,ensure_ascii=False))
            report = validate(json.loads(raw),context)
            mode = "ai_unreviewed"
        except Exception:
            report = fallback(context)
            mode = "template_fallback"
    else:
        report = fallback(context)
    validate(report,context)
    return {"report":report,"scores":context["scores"],"evidence":context["evidence"],
            "mode":mode,"disclaimer":DISCLAIMER,
            "limitations":[] if birth_time_known else ["出生時間未知，已排除不可靠的宮位及角點資訊。"]}

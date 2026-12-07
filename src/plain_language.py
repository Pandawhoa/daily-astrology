"""Plain-language editorial templates; symbolic suggestions, not forecasts."""
PLANET = {
  "sun": [
    "把注意力放回自己的目標",
    "為了證明自己而承擔過多"
  ],
  "moon": [
    "先辨認自己的感受與需求",
    "讓一時的情緒主導決定"
  ],
  "mercury": [
    "把想法說清楚並確認資訊",
    "太快下結論或忽略細節"
  ],
  "venus": [
    "辨認真正重視的人事物",
    "為了討好別人而忽略自身需求"
  ],
  "mars": [
    "將行動力用在一件重要的事上",
    "急於求成或把不同意見視為對立"
  ],
  "jupiter": [
    "探索新的可能並評估資源",
    "高估能力或答應超出負荷的事"
  ],
  "saturn": [
    "建立清楚的界線與可行步驟",
    "對自己過度苛求"
  ],
  "uranus": [
    "嘗試不同的做法",
    "為了求新而倉促改變"
  ],
  "neptune": [
    "留意直覺與想像帶來的啟發",
    "把期待當成已確認的事實"
  ],
  "pluto": [
    "辨認需要調整的長期習慣",
    "過度控制或執著於單一結果"
  ],
  "asc": [
    "調整自己與外界互動的方式",
    "急於向別人證明自己"
  ],
  "mc": [
    "確認長期方向與責任",
    "過度在意外界評價"
  ]
}
DOMAIN = {
  "work": [
    "先選一件最重要的工作，列出下一步",
    "重要回覆先確認內容與對方立場"
  ],
  "finance": [
    "花十分鐘核對近期支出與預算",
    "非必要支出先保留一天考慮時間"
  ],
  "relationship": [
    "找一個合適的時機，向親近的人說明自己的需求",
    "有不同意見時先聽完再回應"
  ],
  "social": [
    "主動確認彼此的期待與分工",
    "避免只憑片段訊息判斷別人的意思"
  ],
  "wellbeing": [
    "安排一段不受打擾的休息時間",
    "不要因待辦事項而忽略基本休息與飲食"
  ]
}
ASPECT = {
    "conjunction": ("這個主題可能值得集中注意","也留意是否投入得過多"),
    "sextile": ("可以從一個小機會開始","不必急著把所有機會都抓住"),
    "square": ("可把阻力當成調整做法的契機","遇到阻力時先不要急著反應"),
    "trine": ("可以善用較順手的做法","仍要確認實際條件"),
    "opposition": ("可試著兼顧兩方需求","避免把不同立場變成非此即彼")
}
OVERRIDES = {
    "sun.sun.conjunction": ("重新確認自己真正想達成的目標","為了證明能力而勉強自己"),
    "mars.asc.opposition": ("把行動力用在自己能掌握的事情上","因為急著推進事情而與人發生摩擦"),
    "moon.mercury.conjunction": ("用清楚的話表達自己的感受","把一時的情緒當作事情的全部"),
    "mars.moon.square": ("先辨認感受再決定如何行動","在情緒高張時急於回應"),
    "jupiter.sun.trine": ("探索符合自己長期方向的機會","把信心等同於實際能力")
}

def focus(rule):
    if rule["id"] in OVERRIDES:
        return OVERRIDES[rule["id"]]
    t,n=rule["transit_id"],rule["natal_id"]
    return PLANET[t][0],PLANET[t][1] if t==n else PLANET[n][1]

def guidance(good,bad,domain):
    g,_=focus(good)
    _,b=focus(bad)
    action,caution=DOMAIN[domain]
    return f"今天可以試著{g}，{ASPECT[good['aspect_id']][0]}。\n適合：{action}。\n留意：避免{b}；{caution}。"

def overview(rule):
    g,b=focus(rule)
    return f"今天可以把重點放在{g}。{ASPECT[rule['aspect_id']][0]}；也提醒自己避免{b}。不必一次完成所有事情，先從能掌握的下一步開始。"

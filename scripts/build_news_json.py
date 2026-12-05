#!/usr/bin/env python3
"""マイ・ニュースブリーフの1号分(JSON)から、ウィジェット用の news.json を作る。
使い方: python3 scripts/build_news_json.py edition.json [picks.json] [prev_news.json] > news.json
prev_news.json を渡すと、終値が取れなかった指標は前回の値をそのまま引き継ぐ（stale: true）。
picks.json は「あなた向け」記事idの配列（任意）。個人の関心データそのものは含めない。"""
import json, sys
ed = json.load(open(sys.argv[1]))
picks = json.load(open(sys.argv[2])) if len(sys.argv) > 2 and sys.argv[2] != "-" else []
prev = {}
if len(sys.argv) > 3:
    try:
        prev = {m["name"]: m for m in json.load(open(sys.argv[3])).get("markets", [])}
    except Exception:
        prev = {}
def missing(m):
    return str(m.get("value", "")).strip() in ("", "—", "-")
markets = []
for m in ed.get("markets", []):
    p = prev.get(m.get("name"))
    if missing(m) and p and not missing(p):
        q = dict(p)
        if not q.get("stale"):
            q["stale"] = True
            q["note"] = "前回値（" + (p.get("note") or "") + "）"
        m = q
    markets.append(m)
items = []
for i in ed.get("items", []):
    src = (i.get("sources") or [{}])[0]
    items.append({
        "id": i["id"], "cat": i["cat"], "imp": i.get("imp", 1),
        "title": i["title"], "summary": i["summary"],
        "url": src.get("url", ""), "source": src.get("name", ""),
    })
ids = {x["id"] for x in items}
picks = [p for p in picks if p in ids]
if not picks:  # 指定がなければ重要度順の上位3本
    picks = [x["id"] for x in sorted(items, key=lambda x: -x["imp"])[:3]]
out = {
    "date": ed["date"], "label": ed.get("label", ed["date"]),
    "headline": ed.get("headline", []), "markets": markets,
    "picks": picks, "items": items,
    "page": "https://claude.ai/artifact/JexwF1HzfYaMYAbrjYzt3W",
}
json.dump(out, sys.stdout, ensure_ascii=False, indent=1)

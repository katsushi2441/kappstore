#!/usr/bin/env python3
"""第38弾 Kurage 法令チェックシートAI（klawnavi）の画面を撮る（2026-12-05）。
画面は公開しているデモ proto.exbridge.jp/klawnavi/ で、ジャンル「情報・個人情報」・所在地 名古屋市を選び、
見本の会社（社員とお客様の個人情報を持つ小さな会社）の答えをボタンで入れたインタビューの途中と、できたチェックシート。
AI の窓口（klawnavi_mcp.php）は、同じ答えを手元の MCP に渡した結果（端末風）。
  /usr/bin/python3 caps.py"""
import html, json, subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/hourei"
KW = Path("/home/kojima/work/klawnavi")
DEMO = "https://proto.exbridge.jp/klawnavi/"
ANS = {"q_personal": "yes", "q_whose": ["customer", "staff"], "q_mynumber": "yes", "q_mynumber_outsource": "no", "q_health": "yes", "q_card": "no",
       "q_outsource": "yes", "q_foreign": ["cloud"], "q_thirdparty": "no", "q_receive": "no", "q_web": ["form", "tags"], "q_cookie_link": "yes",
       "q_mail": "yes", "q_camera": "yes", "q_access": "yes", "q_secret": "unknown", "q_edoc": "yes", "q_software": "yes"}
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    out = subprocess.run(["php", str(KW / "klawnavi_mcp.php")], input="\n".join(json.dumps(m, ensure_ascii=False) for m in msgs) + "\n", capture_output=True, text=True).stdout
    r = json.loads(out.splitlines()[1])["result"]
    if r.get("isError"): raise SystemExit(f"{name}: {r['content'][0]['text']}")
    return json.loads(r["content"][0]["text"])
gen = call("law_genres", {}); cs = call("law_checksheet", {"genres": ["privacy"], "answers": {"privacy": ANS}, "region": "名古屋市"})
print("mcp", cs["count"], cs["needs_check"], len(cs["unanswered"]))
g0 = gen["genres"][0]
lines = [("c", "law_genres（ジャンル）"), ("r", "・".join(f"{g['title']} {g['items']}項目" for g in gen["genres"]) + f"（データ {gen['asof']} 時点）")]
lines += [("c", "law_checksheet（情報・個人情報・名古屋市・見本の会社の答え18問）"), ("r", f"当てはまる項目 {cs['count']}件・要確認 {cs['needs_check']}件・条例/ガイドライン {cs['not_law']}件")]
lines += [("r", f"{x['cite'][:26]:<26}  {x['title'][:22]}" + ("  ［要確認］" if x["needs_check"] else "")) for x in cs["items"][:8]]
lines += [("r", f"…ほか {cs['count'] - 8}件")]
lines += [("n", "※ 読むだけ。項目は人が e-Gov法令検索の条文で確かめたデータからだけ出す（AI は法令を作らない）")]
CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:40px auto 0;width:1240px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:18px 30px;font-size:19px;line-height:1.55;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:10px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:14px;font-size:17px}"""
body = "".join(f'<div class="{k}">{html.escape(t)}</div>' for k, t in lines)
page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; AI の窓口（klawnavi_mcp.php）を呼んだ結果 — e-Gov の条文で確かめたチェック項目</div><div class="body">{body}</div></div></body></html>'
tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")
QS = json.load(open(KW / "php/klawnavi_data/data.json", encoding="utf-8"))["genres"][0]["questions"]
def answer_next(pg):
    if not pg.query_selector("#ans .opt"): return False
    t = pg.eval_on_selector_all("#log .msg:not(.me) .bub", "e=>e[e.length-1].innerText")
    qid = next(q["id"] for q in QS if q["text"] in t)
    v = ANS[qid]
    for one in (v if isinstance(v, list) else [v]):
        pg.click(f'#ans .opt[data-v="{one}"]')
    if isinstance(v, list): pg.click("#ok")
    pg.wait_for_timeout(150); return True
def shoot(b, vp, scale, out):
    ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
    pg.goto(DEMO); pg.wait_for_timeout(1200)
    pg.select_option("#region", "名古屋市"); pg.evaluate("document.getElementById('start').scrollIntoView({block:'start'})"); pg.wait_for_timeout(300); pg.screenshot(path=out("top"))
    pg.click("#go"); pg.wait_for_timeout(500)
    for _ in range(6): answer_next(pg)
    pg.evaluate("document.querySelector('#ans').scrollIntoView({block:'end'})"); pg.wait_for_timeout(500); pg.screenshot(path=out("interview"))
    while answer_next(pg): pass
    pg.wait_for_timeout(900); pg.evaluate("document.getElementById('sheet').scrollIntoView({block:'start'})"); pg.wait_for_timeout(500); pg.screenshot(path=out("sheet"))
    n = pg.eval_on_selector_all("#tbl tbody tr", "e=>e.length"); print("screen rows", n)
    pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
    ctx.close()
with sync_playwright() as p:
    b = p.chromium.launch()
    shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
    shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
    b.close()
print("ok")

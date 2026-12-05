#!/usr/bin/env python3
"""第33弾 Kurage 最低賃金・賃上げ助成金チェック（kchingin）の画面を撮る（2026-12-05）。
画面は公開している kurage.exbridge.jp/kchingin.php/ に、架空の時給の一覧（愛知県・7人。画面の見本と同じ）を入れて計算した結果。
AI の窓口（kchingin_mcp.php）は同じ架空の一覧で呼んだ結果（端末風）。撮った日の時点の状態（令和8年度の助成金は締切後）をそのまま写す。
  /usr/bin/python3 caps.py"""
import html, json, subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/chingin"
KW = Path("/home/kojima/work/kchingin")
DEMO = "https://kurage.exbridge.jp/kchingin.php/"
WAGES = [("パート 佐藤", 1140), ("パート 鈴木", 1140), ("パート 高橋", 1155), ("アルバイト 田中", 1170), ("パート 伊藤", 1195), ("正社員 渡辺", 1225), ("正社員 山本", 1275)]
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    out = subprocess.run(["php", str(KW / "kchingin_mcp.php")], input="\n".join(json.dumps(m) for m in msgs) + "\n", capture_output=True, text=True).stdout
    r = json.loads(out.splitlines()[1])["result"]
    if r.get("isError"): raise SystemExit(f"{name}: {r['content'][0]['text']}")
    return json.loads(r["content"][0]["text"])
mw = call("chingin_minimum_wage", {"pref": "愛知"})["prefectures"][0]
ck = call("chingin_calc", {"pref": "愛知", "wages": [{"label": l, "wage": w} for l, w in WAGES]})
print("mcp", mw["minimum_wage"], ck["monthly_increase"], ck["josei"]["status"])
lines = [("c", "chingin_minimum_wage（愛知県）"), ("r", f"{mw['minimum_wage']:,}円（{mw['previous']:,}円から +{mw['raise']}円・{mw['effective']} 発効・{'適用中' if mw['in_effect'] else 'これから'}）")]
lines += [("c", f"chingin_calc（時給の一覧 {ck['employees']}人・月120時間）"), ("r", f"下回る人 {len(ck['below'])}人・月の人件費 +{ck['monthly_increase']:,}円・年 +{ck['yearly_increase']:,}円")]
lines += [("r", f"  {x['label']}　{x['wage']:,}円 → 不足 {x['short']}円（月 +{x['monthly_increase']:,}円）") for x in ck["below"]]
lines += [("r", f"業務改善助成金：{ck['josei']['status']}（{ck['josei'].get('deadline', '')}まで）→ 次の年度の受付に向けて計画")]
lines += [("n", "※ 画面と同じ数字と式を読むだけ。入力は保存しない。目安の計算（時給の一覧は架空）")]
CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:40px auto 0;width:1240px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:18px 30px;font-size:19px;line-height:1.55;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:10px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:14px;font-size:17px}"""
body = "".join(f'<div class="{k}">{html.escape(t)}</div>' for k, t in lines)
page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; AI の窓口（kchingin_mcp.php）を呼んだ結果 — 架空の時給の一覧</div><div class="body">{body}</div></div></body></html>'
tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")
def to(pg, js, up=20):
    pg.evaluate(f"""()=>{{const h={js};if(h){{h.scrollIntoView();window.scrollBy(0,-{up})}}}}"""); pg.wait_for_timeout(400)
def shoot(b, vp, scale, out):
    ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
    pg.goto(DEMO); pg.wait_for_timeout(1200)
    pg.select_option("#pref", "23"); pg.fill("#wages", "\n".join(f"{l} {w}" for l, w in WAGES)); pg.evaluate("()=>{const t=document.querySelector('#wages');t.style.minHeight='190px';t.scrollTop=0}"); pg.click("#go"); pg.wait_for_timeout(600)
    to(pg, "document.querySelector('#calc')", 10); pg.screenshot(path=out("top"))
    to(pg, "document.querySelector('#out')", 10); pg.screenshot(path=out("result"))
    to(pg, "[...document.querySelectorAll('#out h3')].find(e=>e.textContent.includes('業務改善助成金'))", 20); pg.screenshot(path=out("josei"))
    pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
    ctx.close()
with sync_playwright() as p:
    b = p.chromium.launch()
    shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
    shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
    b.close()
print("ok")

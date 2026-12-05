#!/usr/bin/env python3
"""第32弾 Kurage 取適法チェック（ktoriteki）の画面を撮る（2026-12-05）。
画面は公開している kurage.exbridge.jp/ktoriteki.php/ に、架空の取引（製造委託・発注側 資本金1千万円超5千万円以下・120人／受ける側 1千万円以下・8人）を入れて点検した結果。
AI の窓口（ktoriteki_mcp.php）は同じ架空の取引で呼んだ結果（端末風）。
  /usr/bin/python3 caps.py"""
import html, json, subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/toriteki"
KW = Path("/home/kojima/work/ktoriteki")
DEMO = "https://kurage.exbridge.jp/ktoriteki.php/"
ANS = {"meiji": "y", "hozon": "y", "kijitsu": "n", "tegata": "y", "kyogi": "n", "gengaku": "n", "kaitataki": "n", "juryo": "n", "henko": "y", "rieki": "n", "kyosei": "n", "soukihi": "n", "hofuku": "n"}
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    out = subprocess.run(["php", str(KW / "ktoriteki_mcp.php")], input="\n".join(json.dumps(m) for m in msgs) + "\n", capture_output=True, text=True).stdout
    r = json.loads(out.splitlines()[1])["result"]
    if r.get("isError"): raise SystemExit(f"{name}: {r['content'][0]['text']}")
    return json.loads(r["content"][0]["text"])
ap = call("toriteki_applicability", {"type": "seizo", "orderer_capital_yen": 30000000, "orderer_employees": 120, "contractor_capital_yen": 5000000, "contractor_employees": 8})
ap2 = call("toriteki_applicability", {"type": "eki_b", "orderer_capital_yen": 10000000, "orderer_employees": 150, "contractor_capital_yen": 10000000, "contractor_employees": 40})
sc = call("toriteki_selfcheck", {"side": "orderer", "answers": ANS})
print("mcp", ap["applicable"], ap2["applicable"], len(sc["attention"]))
lines = [("c", "toriteki_applicability（金型の製造を外注・資本金3千万円120人 → 300万円8人）"), ("r", f"対象：{'はい' if ap['applicable'] else 'いいえ'}（{ap['basis']}）")]
lines += [("c", "toriteki_applicability（ビル清掃の再委託・資本金1千万円150人 → 1千万円40人）"), ("r", f"対象：{'はい' if ap2['applicable'] else 'いいえ'}（{ap2['basis']}）")]
lines += [("c", "toriteki_selfcheck（発注する側・13問の答え）"), ("r", f"気をつけるところ {len(sc['attention'])}件")]
lines += [("r", "・" + x["rule"]) for x in sc["attention"]]
lines += [("n", "※ 画面と同じ決まりを読むだけ。入力は保存しない。法律の助言ではない（取引は架空）")]
CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:40px auto 0;width:1240px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:18px 30px;font-size:19px;line-height:1.55;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:10px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:14px;font-size:17px}"""
body = "".join(f'<div class="{k}">{html.escape(t)}</div>' for k, t in lines)
page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; AI の窓口（ktoriteki_mcp.php）を呼んだ結果 — 架空の取引</div><div class="body">{body}</div></div></body></html>'
tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")
def to(pg, sel, up=20):
    pg.evaluate(f"""()=>{{const h=document.querySelector('{sel}');if(h){{h.scrollIntoView();window.scrollBy(0,-{up})}}}}"""); pg.wait_for_timeout(400)
def shoot(b, vp, scale, out):
    ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
    pg.goto(DEMO); pg.wait_for_timeout(1200)
    pg.select_option("#type", "seizo"); pg.select_option("#oc", "30"); pg.select_option("#oe", "200"); pg.select_option("#uc", "5"); pg.select_option("#ue", "50")
    for k, v in ANS.items():
        el = pg.query_selector(f'input[name="{k}"][value="{v}"]')
        if el: el.check()
    to(pg, "#chk", 10); pg.screenshot(path=out("top"))
    to(pg, "#qs", 60); pg.screenshot(path=out("check"))
    pg.click("#go"); pg.wait_for_timeout(500); to(pg, "#out", 20); pg.screenshot(path=out("result"))
    pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
    ctx.close()
with sync_playwright() as p:
    b = p.chromium.launch()
    shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
    shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
    b.close()
print("ok")

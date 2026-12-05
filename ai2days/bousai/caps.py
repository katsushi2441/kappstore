#!/usr/bin/env python3
"""第44弾 Kurage 防災AIチャット（kbousai）の画面を撮る（2026-12-05）。
公開版 kurage.exbridge.jp/kbousai.php/ で、名古屋市中川区尹田町（洪水・高潮の浸水想定がある地点）に「逃げた方がいい？」と聞いて撮る。
画面は入口・答え（規則の判定）・ハザード/警報/観測/避難のカード。撮った日の実際の状況がそのまま写る（平時なら「避難が必要な情報は出ていない」）。
AI の窓口（kbousai_mcp.py）は同じ住所で bousai_ask と bousai_facts を呼んだ結果（端末風）。
  /usr/bin/python3 caps.py"""
import html, json, os, subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/bousai"
B = "https://kurage.exbridge.jp/kbousai.php/"
MCP = "/home/kojima/work/kbousai/kbousai_mcp.py"
ADDR = "愛知県名古屋市中川区尹田町"
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    out = subprocess.run(["python3", MCP], input="\n".join(json.dumps(m, ensure_ascii=False) for m in msgs) + "\n", capture_output=True, text=True, timeout=120,
                         env=dict(os.environ, KBOUSAI_API=B)).stdout
    r = json.loads(out.splitlines()[1])["result"]
    if r.get("isError"): raise SystemExit(f"{name}: {r['content'][0]['text']}")
    return r["content"][0]["text"]
ask = call("bousai_ask", {"address": ADDR, "question": "逃げた方がいい？"}); facts = call("bousai_facts", {"address": ADDR})
(HERE / "caps" / "mcp_raw.txt").write_text(ask + "\n=====\n" + facts, encoding="utf-8")
def pick(t, n):
    return [l for l in t.splitlines() if l.strip() and not l.startswith("出典")][:n]
lines = [("c", f"bousai_ask（{ADDR}・逃げた方がいい？）")] + [("r", l[:70]) for l in pick(ask, 7)]
f = json.loads(facts); w = f["警報・注意報"]; ev = f["市区町村の避難情報"]; rain = f["雨（アメダス）"]
lines += [("c", "bousai_facts（同じ住所）"),
          ("r", f"警報・注意報 {'・'.join(w['発表中']) or '発表なし'}（{w['出典']}）／避難情報 {ev['地域']} {'・'.join(ev['発令']) or '発令なし'}"),
          ("r", f"雨 {rain['観測所']}（{rain['距離km']}km）1時間 {rain['1時間mm']}mm・24時間 {rain['24時間mm']}mm（{rain['時点']}）"),
          ("r", f"キキクル 土砂 {f['キキクル']['土砂災害']['いま'][:3]}・浸水 {f['キキクル']['浸水害（大雨による浸水）']['いま'][:3]}／台風 {len(f['台風'])}件／津波 {f['津波警報・注意報']['この地域']}"),
          ("r", "近い避難先 " + "・".join(f["近い避難先"][:3]))]
lines += [("n", "※ 読むだけ。警戒レベル相当は規則で判定したもの（AI は変えない）・出典 気象庁・国土数値情報・国土地理院・市区町村")]
CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:24px auto 0;width:1260px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:14px 30px;font-size:17px;line-height:1.45;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:8px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:10px;font-size:15px}"""
body = "".join(f'<div class="{k}">{html.escape(t)}</div>' for k, t in lines)
page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; AI の窓口（kbousai_mcp.py）を呼んだ結果</div><div class="body">{body}</div></div></body></html>'
tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")
def shoot(b, vp, scale, out):
    ctx = b.new_context(viewport=vp, device_scale_factor=scale, locale="ja-JP"); pg = ctx.new_page()
    pg.goto(B); pg.wait_for_load_state("networkidle"); pg.fill("#addr", ADDR); pg.wait_for_timeout(200); pg.screenshot(path=out("top"))
    pg.click("button.chip >> text=逃げた方がいい？"); pg.wait_for_timeout(500)
    if pg.locator("#q").input_value(): pg.click("#send")
    pg.wait_for_function("document.querySelector('#log') && document.querySelector('#log').innerText.length > 120", timeout=90000)
    pg.wait_for_function("!document.querySelector('#log').innerText.includes('考えています')", timeout=180000); pg.wait_for_timeout(1000)
    pg.evaluate("()=>window.scrollTo(0,0)"); pg.wait_for_timeout(300); pg.screenshot(path=out("answer"))
    pg.evaluate("()=>{var e=document.querySelector('#c-hazard');e.scrollIntoView({block:'start'});window.scrollBy(0,-20)}"); pg.wait_for_timeout(300); pg.screenshot(path=out("cards"))
    pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
    ctx.close()
with sync_playwright() as p:
    b = p.chromium.launch()
    shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
    shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
    b.close()
print("ok")

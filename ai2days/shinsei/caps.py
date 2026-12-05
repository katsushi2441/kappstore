#!/usr/bin/env python3
"""第40弾 Kurage 申請書記入アシスト（kfillout）の画面を撮る（2026-12-05）。
画面は公開している kurage.exbridge.jp/kfillout.php/ に、同梱の参考例の様式（samples/J-SHIS利用申請（参考例）.docx）を上げた結果と、よく使う情報の画面。
よく使う情報は当社（株式会社エクスブリッジ）の公開している情報。
AI の窓口（kfillout_mcp.py・製品に同梱）は、同じ様式を手元の MCP で調べて書き出した結果（端末風）。
  /usr/bin/python3 caps.py"""
import html, json, os, subprocess, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/shinsei"
KW = Path("/home/kojima/work/kfillout")
DEMO = "https://kurage.exbridge.jp/kfillout.php/"
SAMPLE = KW / "samples/J-SHIS利用申請（参考例）.docx"
env = dict(os.environ, KFILLOUT_OLLAMA="http://192.168.0.3:11434")  # 公開のサービス（kfillout.service）と同じ Ollama
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    out = subprocess.run([str(KW / ".venv/bin/python"), str(KW / "kfillout_mcp.py")], input="\n".join(json.dumps(m, ensure_ascii=False) for m in msgs) + "\n", capture_output=True, text=True, env=env, timeout=600).stdout
    r = json.loads(out.splitlines()[1])["result"]
    if r.get("isError"): raise SystemExit(f"{name}: {r['content'][0]['text']}")
    return json.loads(r["content"][0]["text"])
ins = call("kfillout_inspect", {"path": str(SAMPLE)})
outp = Path(tempfile.mkdtemp()) / "filled.docx"
fil = call("kfillout_fill", {"path": str(SAMPLE), "out": str(outp), "values": {x["id"]: x["値"] for x in ins["欄"] if x["値"]}})  # inspect の値を確かめて渡す（説明どおり）
json.dump({"inspect": ins, "fill": fil}, open(HERE / "caps" / "mcp.json", "w"), ensure_ascii=False, indent=1)
print("mcp", ins["空欄"], ins["埋まる"], fil["埋めた数"])
def src(x): return x["どこから"] or "空のまま"
lines = [("c", "kfillout_inspect（J-SHIS 利用申請・参考例の .docx）"), ("r", f"空欄 {ins['空欄']}か所・自動で埋まる {ins['埋まる']}か所")]
lines += [("r", f"{(x['label'] or '（項目名なし）')[:10]:<10}  {x['行'][:30]}  → {x['値'] or '—'}（{src(x)}）") for x in ins["欄"]]
lines += [("c", "kfillout_fill（確かめた値を渡して、書式そのままで書き出す）"), ("r", f"埋めた {fil['埋めた数']}か所・空のまま {fil['空のまま']}か所 → filled.docx")]
lines += [("n", "※ AI は空欄の見分けだけ。文章は作らない（入るのは日付・保存した会社情報・指定した値）。判定はローカルの gemma4")]
CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:40px auto 0;width:1240px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:18px 30px;font-size:18px;line-height:1.55;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:10px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:14px;font-size:16px}"""
body = "".join(f'<div class="{k}">{html.escape(t)}</div>' for k, t in lines)
page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; AI の窓口（kfillout_mcp.py）を呼んだ結果 — 申請書の様式を書式そのままで埋める</div><div class="body">{body}</div></div></body></html>'
tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")
def shoot(b, vp, scale, out):
    ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
    pg.goto(DEMO); pg.wait_for_timeout(1200); pg.screenshot(path=out("top"))
    pg.set_input_files('input[name="f"]', str(SAMPLE)); pg.click('form[action="./analyze"] button', no_wait_after=True); pg.wait_for_selector('form[action="./download"]', timeout=300000); pg.wait_for_timeout(800)
    pg.evaluate("(function(){var e=document.querySelector('form[action=\\'./download\\']')||document.querySelector('table');if(e)e.scrollIntoView({block:'start'});window.scrollBy(0,-140)})()"); pg.wait_for_timeout(400); pg.screenshot(path=out("result"))
    pg.goto(DEMO + "profile"); pg.wait_for_timeout(1000); pg.screenshot(path=out("profile"))
    pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
    ctx.close()
with sync_playwright() as p:
    b = p.chromium.launch()
    shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
    shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
    b.close()
print("ok")

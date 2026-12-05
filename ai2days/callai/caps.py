#!/usr/bin/env python3
"""第27弾 Kurage 通話AI分析（kcallai）の画面を撮る（2026-12-05）。
画面は公開デモ（proto.exbridge.jp/kcallai/・架空の水まわり修理会社「サンプル水道サービス」・人名・番号はすべて架空）から。
AI の窓口（kcallai_mcp.py）は、デモと同じ見本のデータベースを写して呼んだ結果（端末風）。
  /usr/bin/python3 caps.py"""
import html, json, os, shutil, subprocess, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/callai"
KC = Path("/home/kojima/work/kcallai")
DEMO_DIR = Path("/home/kojima/work/kcallai-sales/demo")
DEMO = "https://proto.exbridge.jp/kcallai/"
T = Path(tempfile.mkdtemp()); shutil.copy(DEMO_DIR / "kcallai.json", T); shutil.copytree(DEMO_DIR / "outputs", T / "outputs", ignore=shutil.ignore_patterns("reports"))
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    out = subprocess.run(["python3", str(KC / "kcallai_mcp.py")], input="\n".join(json.dumps(m) for m in msgs) + "\n", capture_output=True, text=True,
                         env=dict(os.environ, KCALLAI_CONFIG=str(T / "kcallai.json"), KCALLAI_AGENT="Claude")).stdout
    r = json.loads(out.splitlines()[1])["result"]
    if r.get("isError"): raise SystemExit(f"{name}: {r['content'][0]['text']}")
    return json.loads(r["content"][0]["text"])
try:
    sm = call("callai_summary", {}); lost = call("callai_calls", {"outcome": "失注・検討", "limit": 3}); cb = call("callai_callbacks", {})
    c, p = sm["current"], sm["previous"]
    print("mcp", sm["date"], c["total"], len(sm["findings"]), lost["count"], len(cb["callbacks"]))
    lines = [("c", f"callai_summary（{sm['from']}〜{sm['date']}）"),
             ("r", f"着信 {c['total']}件・成約 {c['成約']}件・成約率 {c['win_rate']*100:.0f}%（前の7日 {p['win_rate']*100:.0f}%）"),
             ("r", "失注・検討の理由: " + "・".join(f"{k} {v}件" for k, v in sm["lost_reasons"][:4]))]
    lines += [("r", f"指摘: {f['title'][:44]}") for f in sm["findings"][:2]]
    lines += [("c", "callai_calls（失注・検討）")]
    lines += [("r", f"{x['at'][5:]} {x['caller']} 担当 {x['staff']} {x['outcome']}（{'・'.join(x['reasons']) or '-'}）言えていない: {'・'.join(x['not_said']) or 'なし'}") for x in lost["calls"]]
    lines += [("c", f"callai_callbacks（折り返しが確認できない電話 {len(cb['callbacks'])}件）")]
    lines += [("n", "※ 読むだけ。取り込み・判定・通知・設定の変更はできない（会社・人名・番号はすべて架空）")]
    CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:40px auto 0;width:1240px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:18px 30px;font-size:19px;line-height:1.55;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:10px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:14px;font-size:17px}"""
    body = "".join(f'<div class="{k}">{html.escape(t)}</div>' for k, t in lines)
    page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; AI の窓口（kcallai_mcp.py）を呼んだ結果 — デモと同じ架空の会社</div><div class="body">{body}</div></div></body></html>'
    tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")
    cid = lost["calls"][0]["id"]
    def shoot(b, vp, scale, out):
        ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
        pg.goto(DEMO, wait_until="networkidle"); pg.wait_for_timeout(800); pg.screenshot(path=out("dashboard"))
        pg.goto(DEMO + "call?id=" + __import__("urllib.parse").parse.quote(cid, safe=""), wait_until="networkidle"); pg.wait_for_timeout(500); pg.screenshot(path=out("call"))
        pg.goto(DEMO + "lost", wait_until="networkidle"); pg.wait_for_timeout(500); pg.screenshot(path=out("lost"))
        pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
        ctx.close()
    with sync_playwright() as p:
        b = p.chromium.launch()
        shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
        shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
        b.close()
finally:
    shutil.rmtree(T)
print("ok")

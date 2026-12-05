#!/usr/bin/env python3
"""第29弾 Kurage Security Check（kseccheck）の画面を撮る（2026-12-05）。
公開デモは点数と件数だけの軽い版なので、配布物と同じ設定（直すこと・見えた情報・診断書まで出る）を手元に置き、
当社のサイト https://exbridge.jp/ を診断した画面を撮る（他社のサイトは診断しない・撮らない）。
AI の窓口（kseccheck_mcp.php）は、その手元の写しを呼んだ結果（端末風）。
  /usr/bin/python3 caps.py"""
import html, json, os, re, shutil, subprocess, tempfile, time, secrets, urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/seccheck"
KS = Path("/home/kojima/work/kseccheck/public")
TARGET = "https://exbridge.jp/"
port = next(p for p in range(18300, 18400) if subprocess.run(f"ss -ltn | grep -q ':{p} '", shell=True).returncode != 0)
T = Path(tempfile.mkdtemp())
for n in ("kseccheck.php", "kseccheck_engine.php", "kseccheck_pro.php", "kseccheck_mcp.php"): shutil.copy(KS / n, T)
shutil.copytree(KS / "ksc_assets", T / "ksc_assets"); (T / "ksc_data").mkdir()
tok = secrets.token_hex(32)
(T / "kseccheck_config.php").write_text(f"<?php\ndefine('KSC_API_TOKEN', '{tok}');\n", encoding="utf-8")
srv = subprocess.Popen(["php", "-S", f"127.0.0.1:{port}", "-t", str(T)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
BASE = f"http://127.0.0.1:{port}/kseccheck.php"
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    out = subprocess.run(["php", str(T / "kseccheck_mcp.php")], input="\n".join(json.dumps(m) for m in msgs) + "\n", capture_output=True, text=True,
                         env=dict(os.environ, KSC_URL=BASE, KSC_TOKEN=tok, KSC_AGENT="Claude")).stdout
    r = json.loads(out.splitlines()[1])["result"]
    if r.get("isError"): raise SystemExit(f"{name}: {r['content'][0]['text']}")
    return json.loads(r["content"][0]["text"])
try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(); pg.goto(BASE + "?url=" + urllib.request.quote(TARGET, safe=""), timeout=120000); pg.wait_for_timeout(1000)
        res_url = pg.url; print("result", res_url.split("?")[-1])
        pg.close()
        rs = call("sec_results", {}); r = call("sec_result", {"token": rs["results"][0]["token"]})
        print("mcp", r["score"]["overall"], len(r["findings"]))
        lines = [("c", "sec_results（保存してある診断）")]
        lines += [("r", f"{x['checked_at']}  {x['url']}  {x['score']}点（{x['band']}）") for x in rs["results"][:3]]
        lines += [("c", f"sec_result（{r['url']}）"), ("r", "分野ごとの点: " + "・".join(f"{k} {v}" for k, v in r["score"]["categories"].items()))]
        lines += [("r", f"[{f['severity']}] {f['title'][:40]}") for f in r["findings"][:3]]
        lines += [("r", f"   直し方: {f['fix'][:48]}") for f in r["findings"][:1]]
        c = r["facts"].get("cert") or {}
        if c: lines += [("r", f"証明書: {c.get('issuer')}・期限 {c.get('valid_to')}（あと{c.get('days')}日）・{c.get('protocol')}")]
        lines += [("n", "※ 読むだけ。新しく診断する・消すことはできない（当社のサイトを診断した結果）")]
        CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:40px auto 0;width:1240px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:18px 30px;font-size:19px;line-height:1.55;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:10px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:14px;font-size:17px}"""
        body = "".join(f'<div class="{k}">{html.escape(t)}</div>' for k, t in lines)
        page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; AI の窓口（kseccheck_mcp.php）を呼んだ結果 — 当社のサイトの診断</div><div class="body">{body}</div></div></body></html>'
        tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")
        def shoot(vp, scale, out):
            ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
            pg.goto(BASE); pg.wait_for_timeout(600); pg.fill("input[name=url]", TARGET); pg.screenshot(path=out("top"))
            pg.goto(res_url); pg.wait_for_timeout(800); pg.screenshot(path=out("result"))
            # 手元の PHP には FreeType が無く共有カードの画像が壊れて写るので、撮るときだけ共有の枠を隠す（本番では出る）
            pg.evaluate("""()=>{const s=[...document.querySelectorAll('h2,h3')].find(e=>e.textContent.includes('この結果を共有'));if(s){let b=s;while(b.parentElement&&b.parentElement.tagName!=='MAIN'&&b.parentElement!==document.body)b=b.parentElement;b.style.display='none'}
              const h=[...document.querySelectorAll('h2,h3')].find(e=>e.textContent.includes('直すこと'));if(h){h.scrollIntoView();window.scrollBy(0,-160)}}""")
            pg.wait_for_timeout(400); pg.screenshot(path=out("findings"))
            pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
            ctx.close()
        shoot({"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
        shoot({"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
        b.close()
finally:
    srv.terminate(); shutil.rmtree(T)
print("ok")

#!/usr/bin/env python3
"""第24弾 Kurage Track & GEO & SEO（ktrackgeoseo）の画面を撮る（2026-12-05）。
公開デモは点数だけの版（KTGS_LITE）なので、製品を手元に写して全部出る版で当社サイト（exbridge.jp）を診断して撮る。
計測の画面は、デモサイト（proto.exbridge.jp/ktrackgeoseo/）自身の訪問ログ（IP は持っていない）を手元に写して出す（demo_logs/・git に入れない）。
診断の結果・計測の画面・AI の窓口（ktrackgeoseo_mcp.php）で結果と AIクローラーの集計を読んだ結果（端末風）。
  /usr/bin/python3 caps.py"""
import html, json, os, shutil, subprocess, tempfile, time, secrets, glob, urllib.request, urllib.error, urllib.parse
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/track"
KT = Path("/home/kojima/work/ktrackgeoseo/public")
TARGET = "https://exbridge.jp/"
port = next(p for p in range(18300, 18400) if subprocess.run(f"ss -ltn | grep -q ':{p} '", shell=True).returncode != 0)
T = Path(tempfile.mkdtemp()); shutil.copytree(KT, T / "w", ignore=shutil.ignore_patterns("*.log", "kseo_data", "ktg_data", "ktgs_data")); W = T / "w"
for d in ("kseo_data", "ktg_data", "ktgs_data"): (W / d).mkdir()
for f in glob.glob(str(HERE / "demo_logs/*.log")): shutil.copy(f, W)
tok = secrets.token_hex(32)
(W / "ktrackgeoseo_config.php").write_text(f"<?php\ndefine('KTGS_TITLE', 'SEO・AEO・GEO診断');\ndefine('KTGS_RATE_PER_HOUR', 0);\ndefine('KTGS_API_TOKEN', '{tok}');\n", encoding="utf-8")
(W / "ktrackgeo_config.php").write_text("<?php\ndefine('KTG_TITLE', 'アクセス解析');\ndefine('KTG_OWN_HOSTS', 'proto.exbridge.jp');\ndefine('KTG_GEO_TARGETS', 'https://exbridge.jp/');\ndefine('KTG_CACHE_SECONDS', 0);\n", encoding="utf-8")
srv = subprocess.Popen(["php", "-S", f"127.0.0.1:{port}", "-t", str(W)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
BASE = f"http://127.0.0.1:{port}/ktrackgeoseo.php"
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    out = subprocess.run(["php", str(W / "ktrackgeoseo_mcp.php")], input="\n".join(json.dumps(m) for m in msgs) + "\n", capture_output=True, text=True,
                         env=dict(os.environ, KTGS_URL=BASE, KTGS_TOKEN=tok, KTGS_AGENT="Claude")).stdout
    r = json.loads(out.splitlines()[1])["result"]
    if r.get("isError"): raise SystemExit(f"{name}: {r['content'][0]['text']}")
    return json.loads(r["content"][0]["text"])
def raw(tok_):
    rq = urllib.request.Request(BASE + "?api=mcp", data=b'{"cmd":"results"}', headers={"X-KTGS-Token": tok_})
    try: return urllib.request.urlopen(rq).status
    except urllib.error.HTTPError as e: return e.code
try:
    urllib.request.urlopen(BASE + "?url=" + urllib.parse.quote(TARGET, safe=""), timeout=170).read()   # 診断をかける（結果は ktgs_data に残る）
    assert raw("x" * 64) == 401
    rs = call("seo_results", {}); r = call("seo_result", {"url": TARGET}); c = call("seo_crawlers", {"days": 90})
    print("mcp", rs, len(r.get("seo_fixes", [])), c["visits"], c["ai_crawlers"])
    lines = [("c", "seo_results（保存されている診断）")] + [("r", f"{x['url']}  SEO {x['seo']}・AEO {x['aeo']}・GEO {x['geo']}") for x in rs]
    lines += [("c", f"seo_result（{TARGET} の直すこと・重い順）")]
    lines += [("r", f"[SEO] {x['message'][:44]}") for x in r.get("seo_fixes", [])[:2]]
    lines += [("r", f"[AEO] {x[:44]}") for x in r.get("aeo_fixes", [])[:1]] + [("r", f"[GEO] {x[:44]}") for x in r.get("geo_fixes", [])[:1]]
    lines += [("c", "seo_crawlers（直近90日・デモサイト）")]
    lines += [("r", "AIクローラー: " + "・".join(f"{k} {v}件" for k, v in list(c["ai_crawlers"].items())[:4]))]
    lines += [("r", f"人 {c['visits'].get('human', 0)}・AI {c['visits'].get('ai', 0)}・検索エンジン {c['visits'].get('search', 0)}")]
    lines += [("n", "※ 読むだけ。新しい診断をかける・設定を変えることはできない")]
    CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:40px auto 0;width:1240px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:18px 30px;font-size:19px;line-height:1.55;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:10px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:14px;font-size:17px}"""
    body = "".join(f'<div class="{k}">{html.escape(t)}</div>' for k, t in lines)
    page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; AI の窓口（ktrackgeoseo_mcp.php）を呼んだ結果 — 当社サイトの診断とデモサイトの計測</div><div class="body">{body}</div></div></body></html>'
    tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")
    def shoot(b, vp, scale, out):
        ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
        pg.goto(BASE + "?url=" + urllib.parse.quote(TARGET, safe="")); pg.wait_for_timeout(1500)
        # 共有のカード画像は GD の FreeType で作る。手元の PHP には FreeType が無く画像が欠けるので、撮るときだけ共有の枠を隠す（本番では出る）
        pg.evaluate("""() => { for (const h of document.querySelectorAll('h2,h3,b,strong,div')) { if (h.textContent.trim() === 'この結果を共有する') { let e = h; while (e && !(e.className && /share|card|box/.test(e.className)) && e.parentElement && e.parentElement.tagName !== 'MAIN') e = e.parentElement; (e || h.parentElement).style.display = 'none'; break; } } }""")
        pg.wait_for_timeout(300); pg.screenshot(path=out("result"))
        el = pg.query_selector("text=SEO（Google検索）のカテゴリ")
        if el: pg.evaluate("y => window.scrollTo(0, y)", el.bounding_box()["y"] + pg.evaluate("window.scrollY") - 20); pg.wait_for_timeout(500); pg.screenshot(path=out("fixes"))
        pg.goto(f"http://127.0.0.1:{port}/ktrackgeo.php?dashboard=1&range=90d"); pg.wait_for_timeout(1500); pg.screenshot(path=out("crawlers"))
        pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
        ctx.close()
    with sync_playwright() as p:
        b = p.chromium.launch()
        shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
        shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
        b.close()
finally:
    srv.terminate(); shutil.rmtree(T)
print("ok")

#!/usr/bin/python3
"""販売代理店・営業代理店の募集ページの OGP（1200x630）を「2日でつくる」推しで作る（2026-12-06）。
ユーザー指示「代理店募集、営業パートナー募集のOGP画像も作り直して、２日でつくる推しの画像に」。
  exbridge.jp/sales-partner.html   → exbridge_jp/images/ogp/sales-partner-2days.png（営業代理店募集）
  kurage.exbridge.jp/reseller.html → kurage_web/images/reseller-2days-ogp.png（販売代理店募集）
見出しの一番大きい字は「2日でつくる AI業務システム」（検索・商品の名前）。手数料は他の商材と同じ30%＝1件3万円。
ライトテーマ・左上は本物のロゴ・マスコットは変形させない（contain）。
  /usr/bin/python3 scripts/make_2days_partner_ogp.py
"""
import base64, pathlib, re
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
W = pathlib.Path('/home/kojima/work')
b64 = lambda p: 'data:image/png;base64,' + base64.b64encode(pathlib.Path(p).read_bytes()).decode()
LOGO = b64(W / 'exbridge_jp/images/logo-mark-128.png')
MASCOT = b64(W / 'kurage_web/images/kurage-mascot-cutout.png')
CHIPS = ['BIツール', '受発注', 'AI-OCR', 'LINE CRM', '営業支援(SFA)', '商圏GIS']   # 主なシステム（2026-12-06 ユーザー指示。議事録・補助金検索は推さない）
N = len(re.findall(r"'no' => \d+", (ROOT / 'public/kapp_2days_episodes.php').read_text(encoding='utf-8')))

CSS = """*{margin:0;box-sizing:border-box}
body{width:1200px;height:630px;overflow:hidden;font-family:"Noto Sans CJK JP",sans-serif;color:#13232f;position:relative;
 background:linear-gradient(135deg,#f4fbfa 0%,#eaf6f4 60%,#e3f1ef 100%)}
.bar{position:absolute;left:0;top:0;bottom:0;width:14px;background:linear-gradient(#0b7f86,#14a99a)}
.brand{position:absolute;left:64px;top:40px;display:flex;align-items:center;gap:12px;font-weight:800;font-size:26px}
.brand img{width:46px;height:46px;object-fit:contain}
.main{position:absolute;left:64px;top:112px;width:860px}
.k{font-weight:800;font-size:28px;color:#0a7f86}
.h{font-weight:900;font-size:78px;line-height:1.06;letter-spacing:-1px;margin-top:10px}
.h em{font-style:normal;color:#0a726b}
.o{font-weight:900;font-size:42px;margin-top:14px;white-space:nowrap}
.o small{font-size:28px;color:#4a5e6c;font-weight:800}
.o b{color:#d1495b}
.s{font-size:24px;color:#4a5e6c;margin-top:8px}
.chips{position:absolute;left:64px;bottom:42px;display:flex;gap:10px;flex-wrap:nowrap}
.chips span{background:#fff;border:2px solid #cfe5e2;border-radius:999px;padding:7px 18px;font-weight:800;font-size:23px;color:#0a5f58}
.chips span.more{background:#0a726b;border-color:#0a726b;color:#fff}
.m{position:absolute;right:40px;top:120px;width:260px;height:300px;object-fit:contain}
"""

def html(eyebrow):
    chips = ''.join(f'<span>{c}</span>' for c in CHIPS) + (f'<span class="more">ほか{N - len(CHIPS)}種類</span>' if N > len(CHIPS) else '')
    return f"""<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="bar"></div>
<div class="brand"><img src="{LOGO}">株式会社エクスブリッジ</div>
<div class="main"><div class="k">{eyebrow}｜名古屋・愛知</div>
<div class="h"><em>2日でつくる</em><br>AI業務システム</div>
<div class="o">紹介するだけで、<b>1件3万円</b><small>（受注の30%）</small></div>
<div class="s">100万〜300万円規模の業務システムを、税別10万円・2日（8時間）で</div></div>
<img class="m" src="{MASCOT}"><div class="chips">{chips}</div></body></html>"""

OUTS = [('営業代理店募集', W / 'exbridge_jp/images/ogp/sales-partner-2days.png'),
        ('販売代理店募集', W / 'kurage_web/images/reseller-2days-ogp.png')]
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1200, 'height': 630})
    for eb, out in OUTS:
        pg.set_content(html(eb)); pg.wait_for_timeout(300); pg.screenshot(path=str(out)); print(out)
    b.close()

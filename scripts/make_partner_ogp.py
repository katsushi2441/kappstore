#!/usr/bin/python3
"""販売代理店・営業代理店の募集ページの OGP（1200x630）を作る。
率は商品で30%と10%に分かれる（2027-01-01 利用者決定）ので、画像には「最大30%」とだけ書く。
前の画像の URL（*-2days*.png）も同じ絵で上書きする（前に貼られたリンクに「1件3万円」を残さない）。
  /usr/bin/python3 scripts/make_partner_ogp.py
"""
import base64, pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
W = pathlib.Path('/home/kojima/work')
b64 = lambda p: 'data:image/png;base64,' + base64.b64encode(pathlib.Path(p).read_bytes()).decode()
LOGO = b64(W / 'exbridge_jp/images/logo-mark-128.png')
MASCOT = b64(W / 'kurage_web/images/kurage-mascot-cutout.png')
CHIPS = ['登録無料', 'ノルマなし', '在庫なし', '商談・デモは当社が担当']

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

def html(eyebrow, big, offer):
    chips = ''.join(f'<span>{c}</span>' for c in CHIPS)
    return f"""<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="bar"></div>
<div class="brand"><img src="{LOGO}">株式会社エクスブリッジ</div>
<div class="main"><div class="k">{eyebrow}</div>
<div class="h"><em>{big}</em><br>募集</div>
<div class="o">紹介するだけで、<b>{offer}</b></div>
<div class="s">AIで作る業務システムを、必要としている会社へ</div></div>
<img class="m" src="{MASCOT}"><div class="chips">{chips}</div></body></html>"""

E, K = W / 'exbridge_jp/images/ogp', W / 'kurage_web/images'
OUTS = [('営業パートナー｜名古屋・愛知', '営業代理店', '受注の最大30%', [E / 'sales-partner-2027.png', E / 'sales-partner-2days.png']),
        ('AI業務システム｜全国', '販売代理店', '受注の最大30%', [K / 'reseller-ogp-2027.png', K / 'reseller-2days-ogp.png'])]
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1200, 'height': 630})
    for eb, big, offer, outs in OUTS:
        pg.set_content(html(eb, big, offer)); pg.wait_for_timeout(300); [(pg.screenshot(path=str(o)), print(o)) for o in outs]
    b.close()

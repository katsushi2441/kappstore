#!/usr/bin/python3
"""「2日(8時間)でエンジニアと一緒につくる AI業務システム」の一覧ページ（/ai-2days）の OGP 画像（1200x630）。2026-12-03。

見出しは買い手が得るもの（2日で、エンジニアと一緒に、AI業務システムを）。2026-12-04 ユーザー指示で、従来の開発費（100万〜300万円）との比較を副見出しに入れた。
いま作れる回をチップで並べる（回を足したら CHIPS を直して作り直す）。
一緒につくるエンジニア（BittensorMan）と Kurage のマスコットを右に。どちらも変形させない（object-fit:contain）。
  /usr/bin/python3 scripts/make_2days_ogp.py → public/assets/og/ai-2days.png
"""
import base64, pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'public' / 'assets' / 'og' / 'ai-2days.png'
b64 = lambda p, t: f'data:image/{t};base64,' + base64.b64encode(pathlib.Path(p).read_bytes()).decode()
MASCOT = b64('/home/kojima/work/kurage_web/images/kurage-mascot-cutout.png', 'png')
BTM = b64('/home/kojima/work/kurage_web/images/bittensorman.webp', 'webp')
CHIPS = ['BIツール', '受発注', 'AI-OCR', 'LINE CRM', '営業支援(SFA)', '商圏GIS']   # 主なシステム（2026-12-06 ユーザー指示。議事録・補助金検索は推さない）
# 回が増えたら（第11弾〜・2026-12-05）、チップは最初の10回のまま「ほか◯種類」を足す。回の数は回の定義ファイルから数える
import re as _re
N_EPISODES = len(_re.findall(r"'no' => \d+", (ROOT / 'public' / 'kapp_2days_episodes.php').read_text(encoding='utf-8')))


HTML = """<html><head><meta charset="utf-8"><style>
*{margin:0;box-sizing:border-box}
body{width:1200px;height:630px;overflow:hidden;font-family:"Noto Sans CJK JP",sans-serif;position:relative;background:#f4fbfa;color:#10242b}
.b1{position:absolute;left:-140px;top:-180px;width:640px;height:640px;border-radius:50%;background:#dff3ef}
.b2{position:absolute;right:-160px;bottom:-240px;width:660px;height:660px;border-radius:50%;background:#e6f4f1}
.store{position:absolute;left:64px;top:46px;font-size:26px;font-weight:800;color:#0a8f85}
.tag{position:absolute;left:64px;top:92px;font-size:24px;font-weight:800;color:#fff;background:#0a726b;border-radius:999px;padding:6px 20px}
.k{position:absolute;left:64px;top:164px;font-size:44px;font-weight:900;line-height:1.25;color:#0a5f58}
.h{position:absolute;left:62px;top:228px;font-size:96px;font-weight:900;line-height:1.1;letter-spacing:-1px}
.s{position:absolute;left:66px;top:342px;font-size:29px;font-weight:700;color:#37485a;line-height:1.5;width:760px}
.s s{text-decoration-thickness:3px}
.s2{position:absolute;left:64px;top:384px;font-size:50px;font-weight:900;color:#c2410c;line-height:1.2}
.s2 small{font-size:24px;font-weight:800}
.chips{position:absolute;left:64px;top:462px;display:flex;gap:10px;flex-wrap:wrap;width:860px}
.chips span{background:#fff;border:2px solid #bfe4de;border-radius:999px;padding:5px 15px;font-size:23px;font-weight:800;color:#0a5f58}
.u{position:absolute;left:66px;bottom:18px;font-size:24px;color:#5b6b70}
.p{position:absolute;right:66px;top:36px;width:150px;height:150px;border-radius:24px;object-fit:cover;border:5px solid #fff;box-shadow:0 10px 30px rgba(10,60,60,.18)}
.pl{position:absolute;right:46px;top:194px;width:190px;text-align:center;font-size:22px;font-weight:800;color:#0a5f58;line-height:1.35}
.m{position:absolute;right:20px;bottom:30px;width:260px;height:300px;object-fit:contain}
</style></head><body><div class="b1"></div><div class="b2"></div>
<div class="store">Kurage App Store</div>
<div class="tag">経営者向け・愛知県内</div>
<div class="k">2日(8時間)でエンジニアと一緒につくる</div>
<div class="h">AI業務システム</div>
<div class="s">これまで <s>100万〜300万円</s> かかっていた開発が</div>
<div class="s2">2日・10万円<small>（税別）</small>に</div>
<div class="chips">__CHIPS__</div>
<div class="u">kappstore.exbridge.jp/ai-2days　<b style="color:#0a5f58">全__N__種類から選べる</b></div>
<img class="p" src="__BTM__"><div class="pl">一緒につくる<br>エンジニア</div>
<img class="m" src="__M__"></body></html>"""


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    html = (HTML.replace('__N__', str(N_EPISODES)).replace('__CHIPS__', ''.join(f'<span>{c}</span>' for c in CHIPS))
            .replace('__BTM__', BTM).replace('__M__', MASCOT))
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': 1200, 'height': 630})
        pg.set_content(html)
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(OUT))
        b.close()
    print('→', OUT)


if __name__ == '__main__':
    main()

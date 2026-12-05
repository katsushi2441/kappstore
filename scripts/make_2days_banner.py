#!/usr/bin/python3
"""「2日(8時間)でエンジニアと一緒につくる AI業務システム」へ誘導するバナー（2026-12-04）。
自社のコンテンツ（kurage /oss/・exbridge /saas/・/ai-system/・/ai-it-news/）からシリーズへのリンクに使う。
  横長 1200x400（PC）  → public/assets/og/ai-2days-banner.png
  縦長  720x600（スマホ）→ public/assets/og/ai-2days-banner-sp.png
一覧の OGP（ミント地・左寄せ）と同じ見た目にしない。紺地・中央寄せ・見出しを大きく。マスコットは変形させない（contain）。
回を足したら CHIPS を直して作り直す。
  /usr/bin/python3 scripts/make_2days_banner.py
"""
import base64, pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'public' / 'assets' / 'og'
b64 = lambda p, t: f'data:image/{t};base64,' + base64.b64encode(pathlib.Path(p).read_bytes()).decode()
MASCOT = b64('/home/kojima/work/kurage_web/images/kurage-mascot-cutout.png', 'png')
CHIPS = ['BIツール', '受発注', 'AI-OCR', 'LINE CRM', '営業支援(SFA)', '商圏GIS']   # 主なシステム（2026-12-06 ユーザー指示。議事録は推さない）
# 回が増えたら（第11弾〜・2026-12-05）、チップは最初の10回のまま「ほか◯種類」を足す。回の数は回の定義ファイルから数える
import re as _re
N_EPISODES = len(_re.findall(r"'no' => \d+", (ROOT / 'public' / 'kapp_2days_episodes.php').read_text(encoding='utf-8')))
MORE = f'<span>ほか{N_EPISODES - len(CHIPS)}種類</span>' if N_EPISODES > len(CHIPS) else ''   # スマホ版だけ（横長はボタンに数が出る）

CSS = """*{margin:0;box-sizing:border-box}
body{overflow:hidden;font-family:"Noto Sans CJK JP",sans-serif;position:relative;color:#fff;
 background:radial-gradient(circle at 18% 120%,#11635c 0,rgba(17,99,92,0) 55%),linear-gradient(120deg,#0b1d33 0%,#123a52 60%,#0d5b57 100%)}
.dots{position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.07) 2px,transparent 2px);background-size:26px 26px}
.c{position:absolute;left:0;right:0;text-align:center}
.k{font-weight:800;color:#8fe3d6}
.h{font-weight:900;letter-spacing:-1px;line-height:1.05}
.h em{font-style:normal;color:#ffd166}
.s{font-weight:700;color:#dce8f0}
.s s{color:#9fb2c2;text-decoration-thickness:3px}
.s b{color:#ffd166}
.chips{display:flex;flex-wrap:wrap;justify-content:center}
.chips span{background:rgba(255,255,255,.1);border:2px solid rgba(143,227,214,.6);border-radius:999px;font-weight:800;color:#e9fbf8}
.btn{display:inline-block;background:#ffd166;color:#0b1d33;font-weight:900;border-radius:999px}
.m{position:absolute;object-fit:contain}
"""

WIDE = f"""<html><head><meta charset="utf-8"><style>{CSS}
body{{width:1200px;height:400px}}
.k{{top:24px;font-size:28px}}
.h{{top:62px;font-size:86px}}
.s{{top:170px;font-size:30px}}
.chips{{top:226px;left:190px;right:190px;gap:8px}}
.chips span{{padding:3px 13px;font-size:20px}}
.btn{{position:absolute;left:0;right:0;margin:auto;width:max-content;top:338px;padding:6px 30px;font-size:24px}}
.m{{right:28px;bottom:10px;width:140px;height:170px}}
</style></head><body><div class="dots"></div>
<div class="c k">経営者向け・愛知県内｜エンジニアと一緒に、目の前でつくる</div>
<div class="c h">AI業務システムを、<em>2日で</em>。</div>
<div class="c s">これまで <s>100万〜300万円</s> かかっていた開発が、<b>1日4時間×2日・10万円（税別）</b></div>
<div class="c chips">__CHIPS__</div>
<div class="btn">__N__種類から選べる → ソースコード付き</div>
<img class="m" src="{MASCOT}"></body></html>"""

SP = f"""<html><head><meta charset="utf-8"><style>{CSS}
body{{width:720px;height:600px}}
.k{{top:30px;font-size:30px}}
.h{{top:78px;font-size:82px;line-height:1.12}}
.s{{top:278px;font-size:30px;line-height:1.45}}
.chips{{top:376px;left:40px;right:40px;gap:8px}}
.chips span{{padding:2px 12px;font-size:22px}}
.m{{right:16px;bottom:8px;width:100px;height:120px}}
</style></head><body><div class="dots"></div>
<div class="c k">エンジニアと一緒に、目の前でつくる</div>
<div class="c h">AI業務システムを<br><em>2日で</em>。</div>
<div class="c s"><s>100万〜300万円</s> の開発が<br><b>2日・10万円（税別）</b>・ソースコード付き</div>
<div class="c chips">__CHIPS____MORE__</div>
<img class="m" src="{MASCOT}"></body></html>"""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    chips = ''.join(f'<span>{c}</span>' for c in CHIPS)
    with sync_playwright() as p:
        b = p.chromium.launch()
        for html, (w, hgt), name in ((WIDE, (1200, 400), 'ai-2days-banner.png'), (SP, (720, 600), 'ai-2days-banner-sp.png')):
            pg = b.new_page(viewport={'width': w, 'height': hgt})
            pg.set_content(html.replace('__CHIPS__', chips).replace('__N__', str(N_EPISODES)).replace('__MORE__', MORE))
            pg.wait_for_timeout(300)
            pg.screenshot(path=str(OUT / name))
            print('→', OUT / name)
        b.close()


if __name__ == '__main__':
    main()

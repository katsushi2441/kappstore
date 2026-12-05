#!/usr/bin/python3
"""第51弾 Leantime の縦長 PV 用の画面（1080x1920）を作る（2026-12-06）。
動いている Leantime は無いので、Leantime 日本語導入キットを作るときに v3.13.2 で撮った実画面（leantime-kit-sales/pv/caps・leantime-kit/outputs/shots）を、
読める範囲に切り出して縦長の紺の台に置く（文字は作らない。実画面のまま）。
  /usr/bin/python3 caps.py"""
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
W = Path('/home/kojima/work')
SRC = {'kanban': (W / 'leantime-kit-sales/pv/caps/01-kanban.png', (340, 240, 960, 1080)),
       'milestone': (W / 'leantime-kit-sales/pv/caps/02-gantt.png', (660, 300, 1460, 620)),
       'hub': (W / 'leantime-kit-sales/pv/caps/03-hub.png', (330, 90, 1600, 900)),
       'csv': (W / 'leantime-kit-sales/pv/caps/04-csv.png', (330, 160, 1910, 760))}
for k, (src, box) in SRC.items():
    im = Image.open(src).convert('RGB').crop(box)
    w = 1040; h = round(im.height * w / im.width)
    im = im.resize((w, h), Image.LANCZOS)
    c = Image.new('RGB', (1080, 1920), (12, 52, 66))
    c.paste(im, (20, max(160, (1920 - h) // 2 - 200)))
    c.save(HERE / 'caps' / f'sp-{k}.png'); print(k, im.size)

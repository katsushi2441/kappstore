#!/usr/bin/python3
"""第52弾 Zammad の縦長 PV 用の画面（1080x1920）を作る（2026-12-06）。
Zammad 日本語導入キットを作るときに 7.2.2 で撮った実画面（zammad-kit/outputs/shots・1280x900）を、
読める範囲に切り出して縦長の紺の台に置く（文字は作らない。実画面のまま）。
  /usr/bin/python3 caps.py"""
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
S = Path('/home/kojima/work/zammad-kit/outputs/shots')
SRC = {'overview': (S / 'cfg_overview_all.png', (540, 0, 1280, 400)),
       'ticket': (S / 'cfg_ticket_zoom.png', (260, 20, 1280, 720)),
       'sla': (S / 'cfg_sla_edit.png', (540, 0, 1280, 320)),
       'faq': (S / 'kb_05_public_answer.png', (180, 130, 1100, 430))}
for k, (src, box) in SRC.items():
    im = Image.open(src).convert('RGB').crop(box)
    w = 1040; h = round(im.height * w / im.width)
    im = im.resize((w, h), Image.LANCZOS)
    c = Image.new('RGB', (1080, 1920), (12, 52, 66))
    c.paste(im, (20, max(160, (1920 - h) // 2 - 200)))
    c.save(HERE / 'caps' / f'sp-{k}.png'); print(k, im.size)

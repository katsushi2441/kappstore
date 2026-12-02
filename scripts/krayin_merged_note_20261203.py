#!/usr/bin/env python3
"""Krayin CRM キット（11e7c1d9a83d1ca3）の商品ページの「本家に日本語が無い・プルリクエスト未マージ」を事実に直す（2026-12-03 ユーザー「krayinページも直して」）。
本家 PR #2638 は 2026-09-01 に 2.2 へマージ、v2.2.6（2026-09-10）以降のリリースに ja が入っている（gh で確認）。
直前の台帳を outputs/kit_titles_20261203/ledger_backup_krayin_<日時>.json に控えてから、summary と body の該当2か所だけ書き換える。"""
import json, subprocess, sys, os, shutil
from datetime import datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts'))
from apply_seo_meta import ftp_base, REMOTE
O = os.path.join(ROOT, 'outputs', 'kit_titles_20261203') + '/'
cur = O + 'apps_krayin.json'
subprocess.run(['curl', '-s', '-o', cur, ftp_base() + REMOTE], check=True)
bk = O + 'ledger_backup_krayin_' + datetime.now().strftime('%Y%m%d_%H%M%S') + '.json'; shutil.copy(cur, bk)
d = json.load(open(cur, encoding='utf-8'))
a = [x for x in d['apps'] if x['id'] == '11e7c1d9a83d1ca3'][0]
R = [
 ('summary', 'ただし日本語ファイルが本家に入っておらず（当社が全2,392キーを翻訳して本家へプルリクエスト提出中）、公式手順もVPS・Docker前提です。',
  '日本語ファイルは当社が翻訳して本家に取り込まれ、v2.2.6（2026年9月）から公式の配布に入っています。ただ、公式手順はVPS・Docker前提です。'),
 ('body', '**Krayin本家には日本語ロケールが入っていません。**（本家の言語は ar / en / es / fa / ko / pt_BR / tr / vi / zh_CN の9つ）\n\n当社が全2,392キーを翻訳し、**本家へプルリクエストも提出しています**（この記事の時点で未マージ）。本家に取り込まれれば公式配布に入りますが、それまではこのキットの `ja/` が唯一の実用的な日本語版です。',
  '**Krayin の日本語ファイルは、当社が翻訳して本家に取り込まれました。**（2026年9月1日にマージ、v2.2.6 以降のリリースに ja が入っています）\n\nこのキットの `ja/` は全2,392キーの版です。表示言語は .env ではなく DB の設定で決まるなど、ファイルを置くだけでは日本語にならない所は構築手順書で扱っています。'),
]
for k, old, new in R:
    if old not in a[k]: sys.exit(f'見つからない: {k}')
    a[k] = a[k].replace(old, new)
p = O + 'apps_krayin_new.json'; json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
subprocess.run(['curl', '-s', '-T', p, ftp_base() + REMOTE], check=True)
chk = O + 'apps_krayin_check.json'; subprocess.run(['curl', '-s', '-o', chk, ftp_base() + REMOTE], check=True)
dd = json.load(open(chk, encoding='utf-8'))
c = [x for x in dd['apps'] if x['id'] == '11e7c1d9a83d1ca3'][0]
print('書き戻し', 'ok' if all(new in c[k] for k, _, new in R) else 'NG', '件数', len(dd['apps']), '/', len(d['apps']), '控え', bk)

#!/usr/bin/env python3
"""Docspell キット（7f9481c10a09b560）の商品ページの「本家へプルリクエスト提出中・本家反映前」を事実に直す（2026-12-11 ユーザー「書き換えて、zip も入れ替えて」）。
本家 PR #3349 は 2026-12-11 05:16 JST に master へマージ（gh で確認）。正式版は v0.43.0 のまま。
（同日 05:40 追記）マージ後の master はビルドが落ちていて（#3346 で増えた文言の ja が無い）Nightly にも入っていないため、
「Nightly 版で使える」の1か所を消した。--fix-nightly で、その直しだけを当てる。
直前の台帳を outputs/docspell_merged_20261211/ledger_backup_<日時>.json に控えてから、該当の文だけ書き換える。"""
import json, subprocess, sys, os, shutil
from datetime import datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts'))
from apply_seo_meta import ftp_base, REMOTE
O = os.path.join(ROOT, 'outputs', 'docspell_merged_20261211') + '/'
ID = '7f9481c10a09b560'
DRY = '--apply' not in sys.argv
cur = O + 'apps.json'
subprocess.run(['curl', '-s', '-o', cur, ftp_base() + REMOTE], check=True)
d = json.load(open(cur, encoding='utf-8'))
a = [x for x in d['apps'] if x['id'] == ID][0]
R = [
 ('、本家へは「日本語UIの追加」としてプルリクエストを提出しています。',
  '、本家へは「日本語UIの追加」としてプルリクエストを出し、**2026年12月11日に本家に取り込まれました**（次の正式版から設定で日本語を選べます）。'),
 ('**このキットは、その日本語UIを今すぐ当てる方法と、',
  '**このキットは、正式版が出るまでの間に日本語UIを当てる方法と、'),
 ('：本家反映前に使う2通り（公式イメージのまま', '：正式版が出るまでに使う3通り（本家の Nightly 版／公式イメージのまま'),
 ('本家に取り込まれれば、以降のバージョンでは差し替えは不要になります',
  '日本語UIは本家に取り込まれたので、次の正式版からは差し替えは不要です'),
]
if '--add-nightly' in sys.argv:  # 同日 06:30 #3380 マージ後の Nightly に日本語が入ったのを配布物で確かめたので足し直す
    R = [('：正式版が出るまでに使う2通り（公式イメージのまま', '：正式版が出るまでに使う3通り（本家の開発版（Nightly）を使う方法／公式イメージのまま')]
if '--fix-nightly' in sys.argv:
    R = [('：正式版が出るまでに使う3通り（本家の Nightly 版／公式イメージのまま', '：正式版が出るまでに使う2通り（公式イメージのまま')]
for k in ('summary', 'body'):
    for old, new in R:
        if old in a.get(k, ''):
            print(k, 'あり:', old[:30])
miss = [old for old, _ in R if not any(old in a.get(k, '') for k in ('summary', 'body'))]
if miss:
    print('見つからない:', [m[:30] for m in miss]); sys.exit(1)
if DRY:
    print('dry-run（--apply で書き込む）'); sys.exit(0)
shutil.copy(cur, O + 'ledger_backup_' + datetime.now().strftime('%Y%m%d_%H%M%S') + '.json')
for k in ('summary', 'body'):
    for old, new in R:
        a[k] = a.get(k, '').replace(old, new)
p = O + 'apps_new.json'; json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
subprocess.run(['curl', '-s', '-T', p, ftp_base() + REMOTE], check=True)
chk = O + 'apps_check.json'; subprocess.run(['curl', '-s', '-o', chk, ftp_base() + REMOTE], check=True)
dd = json.load(open(chk, encoding='utf-8'))
c = [x for x in dd['apps'] if x['id'] == ID][0]
print('書き戻し', 'ok' if all(new in (c['summary'] + c['body']) for _, new in R) else 'NG', '件数', len(dd['apps']), '/', len(d['apps']), 'file', c.get('file'), c.get('filesize'))

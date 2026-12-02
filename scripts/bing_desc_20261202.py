#!/usr/bin/env python3
"""OSS 導入キットの説明文（seo_desc）の書き出しを製品名にする（2026-12-02 ユーザー「kappstoreもアクセス増やしたい」→ 提案3「Bing 向けに説明文の書き出しを製品名から」）。
Bing・Google の検索結果は説明文の頭が目立つ。検索されているのは製品名（docmost・vikunja など）なので、頭に「製品名 日本語導入キット。」を置き、
元の説明文をそのあとに続ける。長さは apply_seo_meta.py と同じ 50〜120（全角1・半角0.5）に収め、はみ出す分は文の切れ目で切る。題名は変えない。
  --dry: 新旧を outputs/bing_desc_20261202/plan.json に書くだけ / --apply: 台帳を退避してから書き戻し、読み直して確かめる"""
import json, os, re, subprocess, sys
from datetime import datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import apply_seo_meta as s
OUT = os.path.join(ROOT, 'outputs', 'bing_desc_20261202')
P = {  # 台帳の id → 製品名（検索で打たれる綴り）
 '9d27eb0ebe2fc7e0': 'EspoCRM', '11e7c1d9a83d1ca3': 'Krayin CRM', '6d0e2c491e4170da': 'FreeScout', '495b5aca4ee119db': 'BillionMail',
 'a3b60acb11b65f47': 'Decap CMS', '104c05db7779a709': 'LibreDesk', '53493d74a09cfd8c': '広聴AI', 'b81d730eb535b454': 'CodeAlmanac',
 '767ea5a2f7963f2a': 'Vikunja', '7495b31ca104b483': 'Docmost', '1364b33c7d1cde58': 'Planka', '7f9481c10a09b560': 'Docspell',
 '8adb859f30cb8cc5': 'PDFMathTranslate', '2c8193abe130c90c': 'paperless-ngx', 'a5109169d3b23989': 'Appsmith', 'b34e36cfaad27a14': 'FixMyStreet',
 '025aa9bee5dd411e': 'Alaveteli', '1e290ba90da9b3e9': 'TheyWorkForYou', '302ada8100bb954f': 'OpenVPM', 'f543c9cbd613871b': 'DocuSeal',
 'df2e650ed0c59bae': 'Zammad', '38cdb7bf9e3504b9': 'OCRmyPDF', 'b3654ce58ec539b3': 'Leantime', '105556250f6cfa8d': 'NocoDB',
 'db3bf74ddbe29835': 'Baserow', 'd5227ad09ccf969e': 'Budibase', '1cc9b2d4ba1a853f': 'listmonk', '0bb3640c5a9b243d': 'OHIF Viewer＋Orthanc',
}
W = s.visible_length


def fit(text, mx=120):
    if W(text) <= mx:
        return text
    cut = ''
    for sent in re.findall(r'[^。]*。?', text):
        if not sent: continue
        if W(cut + sent) > mx: break
        cut += sent
    return cut


def build(name, old):
    head = f'{name} 日本語導入キット。'
    body = old
    # 頭に「製品名 日本語導入キット。」を置くので、元の文の「…導入キットです。」は言い換えて重ねない
    body = re.sub(r'ための(日本語)?導入(・運用)?キットです。', 'ための手順一式です。', body, count=1)
    body = re.sub(r'の(日本語)?導入(・運用)?キットです。', '。', body, count=1)
    body = re.sub(r'(る|う|す|く)(日本語)?導入(・運用)?キット(です)?(（[^）]*）)?。', r'\1手順一式\5です。', body, count=1)
    body = body.replace('。。', '。')
    new = fit(head + body)
    if W(new) < s.DESC_MIN:
        new = fit(head + old)
    return new


def main():
    apply = '--apply' in sys.argv
    base = s.ftp_base()
    cur = os.path.join(OUT, 'apps_live.json')
    subprocess.run(['curl', '-s', '-o', cur, base + s.REMOTE], check=True)
    data = json.load(open(cur, encoding='utf-8'))
    plan = []
    for a in data['apps']:
        if a['id'] not in P: continue
        old = a.get('seo_desc') or a.get('summary', '')[:200]
        new = build(P[a['id']], old)
        assert s.DESC_MIN <= W(new) <= s.DESC_MAX, (a['id'], W(new), new)
        plan.append({'id': a['id'], 'name': a['name'], 'old': old, 'new': new})
        a['seo_desc'] = new
    json.dump(plan, open(os.path.join(OUT, 'plan.json'), 'w'), ensure_ascii=False, indent=1)
    print('対象', len(plan), '/ 想定', len(P))
    if not apply:
        return
    bak = os.path.join(OUT, 'ledger_backup_%s.json' % datetime.now().strftime('%Y%m%d_%H%M%S'))
    os.replace(cur, bak)
    new = os.path.join(OUT, 'apps_new.json')
    json.dump(data, open(new, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    subprocess.run(['curl', '-s', '--fail', '-T', new, base + s.REMOTE], check=True)
    chk = os.path.join(OUT, 'apps_verify.json')
    subprocess.run(['curl', '-s', '-o', chk, base + s.REMOTE], check=True)
    v = {a['id']: a for a in json.load(open(chk, encoding='utf-8'))['apps']}
    ok = sum(1 for p in plan if v[p['id']].get('seo_desc') == p['new'])
    print('書き戻し', ok, '/', len(plan), '台帳', len(v), '退避', bak)


main()

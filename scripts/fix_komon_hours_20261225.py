#!/usr/bin/env python3
"""商品ごとの文に残る顧問契約の古い表記「月15時間・税別150,000円」を「月16時間・税別160,000円」に直す（2026-12-25 利用者「古い表示の直しも進めて」）。
AI-IT顧問・AI-SNS顧問は、いまどちらも月16時間・税別160,000円（exbridge.jp/ai-it-komon.html・ai-sns-komon.html）。
同時に、Kurage ポスティング記録（488e3b290d0db8a9）の本文に、チラシ配布の形の説明を足す（kposting-sales/store/body.md）。
台帳は outputs/ に控え → apps.json.new → 大きさと中身を確かめる → 名前の付け替え。ほかの項目（file・価格など）は変えない。
  set -a; . /home/kojima/work/aixec/.env; set +a; /usr/bin/python3 fix_komon_hours_20261225.py [--go]
"""
import ftplib, io, json, os, sys, time
R = '/web/kappstore_exbridge_jp/kapp_data/apps.json'; KP = '488e3b290d0db8a9'
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'outputs')
BODY = '/home/kojima/work/kposting-sales/store/body.md'
f = ftplib.FTP(os.environ['FTP_HOST'], timeout=600); f.login(os.environ['FTP_USER'], os.environ['FTP_PASS'])
def get(p):
    b = io.BytesIO(); f.retrbinary('RETR ' + p, b.write); return b.getvalue()
raw = get(R); L = json.loads(raw); old = json.loads(raw)
def fix(v):
    if isinstance(v, str): return v.replace('月15時間・税別150,000円', '月16時間・税別160,000円').replace('月15時間', '月16時間')
    if isinstance(v, list): return [fix(x) for x in v]
    if isinstance(v, dict): return {k: fix(x) for k, x in v.items()}
    return v
kp = next(a for a in L['apps'] if a['id'] == KP); b = kp['body']
def rep(a, c):
    global b
    assert b.count(a) == 1, a[:30]; b = b.replace(a, c)
if 'チラシ配布の形' not in b:
    rep('### 使い道', '''### 店や塾のチラシ配布で使う（設定を1行変える）

選挙でなく、ポスティング会社や店がチラシを配る仕事で使う「チラシ配布の形」に切り替えられます。

- **案件ごと**：お客様・チラシ・期間ごとに、町ごとの予定の部数、配った部数、持ち帰った部数を分けて記録
- **色分け**：「まだ・途中・配った」で町を塗り分け、残りが分かる
- **投函しない場所**：お断りの建物などを地図に残し、どの案件の画面にも出す
- **お客様に見せる報告**：配った部数、町ごとの表、塗り分けた地図のページ。案件ごとの長いアドレスで渡し、記録した人の名前・メモ・投函しない場所は載せない。印刷もできる
- **町のデータ**：国勢調査の境界データ（e-Stat）から、町の名前と世帯数を取り込む道具つき

公開しているデモは選挙向けの形です。反響や来店の数を示すものではありません。配布する人の位置は記録しません。

### 使い道''')
    rep('チラシを配った区域と部数を地図で管理する（投票区の区域を配布エリアとして使う）', '配る町と予定の部数を案件ごとに管理し、配った結果をお客様に報告する')
kp['body'] = b
for i, a in enumerate(L['apps']): L['apps'][i] = fix(a)
ch = []
for a, o in zip(L['apps'], old['apps']):
    k = [x for x in a if a[x] != o.get(x)]
    if k: a['updated_at'] = int(time.time()); ch.append(a['id']); print(a['id'], a['name'][:46], k)
s = json.dumps(L, ensure_ascii=False, separators=(',', ':'))
assert len(L['apps']) == len(old['apps']) and '月15時間' not in s and '税別150,000円' not in s
print(len(ch), '件')
if '--go' in sys.argv and ch:
    st = time.strftime('%Y%m%d_%H%M%S'); bk = f'{OUT}/ledger_backup_{st}.json'; open(bk, 'wb').write(raw)
    new = s.encode(); f.storbinary('STOR ' + R + '.new', io.BytesIO(new)); assert get(R + '.new') == new
    assert get(R) == raw, '台帳がほかの作業で変わった。やり直す'
    f.rename(R + '.new', R); assert get(R) == new
    open(BODY, 'w').write(next(a for a in L['apps'] if a['id'] == KP)['body'] + '\n'); print('書いた。控え', bk)
f.quit()

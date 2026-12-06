#!/usr/bin/python3
"""OSS をカスタマイズする回（第51弾 leantime〜）を spec.json 1つから組み立てる（2026-12-06）。
  /usr/bin/python3 tools/oss_episode.py <slug>            … 回の定義・画面・誘導枠・blog.json・PV の材料まで
  /usr/bin/python3 tools/oss_episode.py <slug> --check    … spec.json の中身の点検だけ

spec.json（kappstore/ai2days/<slug>/spec.json）の形:
  "php":   回の定義（kapp_2days_episodes.php の1件と同じキー。shots は [[元の画像の絶対パス, 見出し, 説明], …]）
  "links": {"label", "rx", "ctitle", "ctext"}   … tools/add_links.py に渡すもの
  "blog":  blog.json と同じキー
  "caps":  [{"key", "src", "box": [x0,y0,x1,y1]}, …]  … PV 用の縦長画面（4枚）
  "pv":    {"reading", "must_hear", "telops": [[main, sub] × 6], "poster_main", "h3_a", "h3_b"}
すでに入っているもの（回の定義・誘導枠）は触らない。数字は各キットの実測だけを書くこと。"""
import json, re, shutil, subprocess, sys
from pathlib import Path
from PIL import Image

AI = Path(__file__).resolve().parent.parent
KS = AI.parent
slug = sys.argv[1]
D = AI / slug
spec = json.load(open(D / 'spec.json', encoding='utf-8'))
P = spec['php']


def php_str(v):
    return "'" + str(v).replace('\\', '\\\\').replace("'", "\\'") + "'"


def php_val(v):
    if isinstance(v, bool):
        return 'true' if v else 'false'
    if isinstance(v, int):
        return str(v)
    if isinstance(v, list):
        return '[' + ', '.join(php_val(x) for x in v) + ']'
    return php_str(v)


def check():
    need = ['no', 'app', 'product', 'short', 'src_line', 'base_card', 'includes', 'seo_title', 'seo_desc', 'title', 'h1', 'desc',
            'lead', 'pains', 'gets', 'days', 'need_data', 'need_place', 'faq_place', 'shots_note', 'shots', 'faq']
    miss = [k for k in need if k not in P]
    errs = []
    if miss: errs.append(f'php に無いキー: {miss}')
    if len(P.get('seo_title', '')) > 32: errs.append(f"seo_title が32字超: {len(P['seo_title'])}")
    for s in P.get('shots', []):
        if not Path(s[0]).exists(): errs.append(f'画面が無い: {s[0]}')
    for c in spec.get('caps', []):
        if not Path(c['src']).exists(): errs.append(f"caps の元が無い: {c['src']}")
    if len(spec.get('pv', {}).get('telops', [])) != 6: errs.append('pv.telops は6つ')
    for k in ['label', 'rx', 'ctitle', 'ctext']:
        if k not in spec.get('links', {}): errs.append(f'links.{k} が無い')
    for k in ['file', 'title', 'intro', 'base_line', 'base_note', 'demo', 'ai_heading', 'ai', 'related', 'seo_title', 'head_keyword']:
        if k not in spec.get('blog', {}): errs.append(f'blog.{k} が無い')
    if '持ち帰' in json.dumps(spec, ensure_ascii=False): errs.append('「持ち帰る」と書かない（「手に入る」）')
    if '題材' in json.dumps(spec, ensure_ascii=False): errs.append('「題材」と書かない')
    return errs


errs = check()
if errs:
    print('NG', slug); [print('  -', e) for e in errs]; sys.exit(1)
if '--check' in sys.argv:
    print('OK', slug); sys.exit(0)
PREVIEW = '--preview' in sys.argv   # PV 用の縦長画面だけ <slug>/caps に作る（共有のファイルは触らない）


def make_caps():
  (D / 'caps').mkdir(exist_ok=True)
  for c in spec['caps']:
      im = Image.open(c['src']).convert('RGB').crop(tuple(c['box']))
      w = 1040; h = round(im.height * w / im.width)
      if h > 1500:
          h = 1500; w = round(im.width * h / im.height)
      im = im.resize((w, h), Image.LANCZOS)
      cv = Image.new('RGB', (1080, 1920), (12, 52, 66))
      cv.paste(im, ((1080 - w) // 2, max(160, (1920 - h) // 2 - 200)))
      cv.save(D / 'caps' / f"sp-{c['key']}.png")


if PREVIEW:
    make_caps(); print('preview', slug, '→', D / 'caps'); sys.exit(0)
# 1. 画面を public/assets/2days/<slug>/ へ
A = KS / 'public' / 'assets' / '2days' / slug
A.mkdir(parents=True, exist_ok=True)
shots = []
for i, (src, h, t) in enumerate(P['shots']):
    name = re.sub(r'[^a-z0-9_-]', '', Path(src).stem.lower()) or f'shot{i+1}'
    dst = A / f'{name}.png'
    im = Image.open(src).convert('RGB')
    if im.width > 1600:
        im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
    im.save(dst, optimize=True)
    shots.append([f'assets/2days/{slug}/{name}.png', h, t])

# 2. 回の定義
EP = KS / 'public' / 'kapp_2days_episodes.php'
s = EP.read_text(encoding='utf-8')
if f"\n  '{slug}' => [" not in s:
    order = ['no', 'app', 'product', 'short', 'src_line', 'base_card', 'no_demo', 'includes', 'seo_title', 'seo_desc', 'title', 'h1', 'desc', 'lead',
             'pains', 'gets', 'days', 'need_data', 'need_place', 'faq_place', 'shots_note', 'shots', 'faq']
    vals = dict(P, shots=shots, no_demo=P.get('no_demo', True))
    lines = [f"  '{slug}' => [", f"    // 第{P['no']}弾（OSS をカスタマイズする回）。spec: ai2days/{slug}/spec.json から tools/oss_episode.py で生成"]
    for k in order:
        if k in vals:
            lines.append(f"    '{k}' => {php_val(vals[k])},")
    lines.append('  ],\n')
    i = s.rfind(');')
    s = s[:i] + '\n'.join(lines) + s[i:]
    EP.write_text(s, encoding='utf-8')
    r = subprocess.run(['php', '-l', str(EP)], capture_output=True, text=True)
    print('回の定義を追加', r.stdout.strip())
    if r.returncode: sys.exit('php -l で NG')
else:
    print('回の定義はすでにある')

# 3. 誘導枠（kpayload・ainews・note・exbridge.jp トップ）
L = spec['links']
subprocess.run(['/usr/bin/python3', str(AI / 'tools' / 'add_links.py'), slug, str(P['no']), L['label'], P['product'], L['rx'], L['ctitle'], L['ctext']], check=True)

# 4. blog.json
_v = json.load(open(D / 'blog.json', encoding='utf-8')).get('video', False) if (D / 'blog.json').exists() else False   # PV 公開後に作り直しても動画を消さない
json.dump(dict(spec['blog'], video=_v), open(D / 'blog.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

make_caps()

# 6. pv.json と H3 の指示
V = spec['pv']
Q = '/home/kojima/work/kpvgen/outputs/h3_queue'
keys = [c['key'] for c in spec['caps']]
tel = V['telops']
img = lambda k, t: {'type': 'image', 'file': str(D / 'caps' / f'sp-{k}.png'), 'duration': 6.5 if k in keys[:2] else 4.5,
                    'zoom_from': 1.0, 'zoom_to': 1.04, 'origin': ['50%', '40%'], 'telop': {'main': t[0], 'sub': t[1]}}
pv = {
    'id': f'ai-2days-{slug}-pv-40s',
    'name': f"2日シリーズ第{P['no']}弾 {P['product']}の日本語導入・カスタマイズ 40秒PV 縦長（ショート兼用）",
    'width': 1080, 'height': 1920,
    'narration': {'reading': V['reading'], 'delay': 1.0, 'must_hear': V['must_hear']},
    'scenes': [
        {'type': 'clip', 'file': f'{Q}/h3-2d-{slug}-a-8s.mp4', 'duration': 6.5, 'fit': 'blur', 'audio_volume': 0.12, 'telop': {'main': tel[0][0], 'sub': tel[0][1], 'at': 0.5}},
        img(keys[0], tel[1]), img(keys[1], tel[2]),
        {'type': 'clip', 'file': f'{Q}/h3-2d-{slug}-b-8s.mp4', 'duration': 6, 'fit': 'blur', 'audio_volume': 0.12, 'telop': {'main': tel[3][0], 'sub': tel[3][1], 'at': 0.3}},
        img(keys[2], tel[4]), img(keys[3], tel[5]),
        {'type': 'endcard', 'duration': 6, 'title': f"{P['product']}のカスタマイズを\n2日で — 第{P['no']}弾", 'sub': f"{P['src_line']}・愛知県内",
         'url1': f'kappstore.exbridge.jp/ai-2days-{slug}', 'url2': '株式会社エクスブリッジ（名古屋）',
         'image': '/home/kojima/work/kurage_web/images/kurage-mascot-cutout.png', 'credit': '映像生成: MiniMax H3（セルフホスト）'},
    ],
    'poster': {'time': 7.0, 'main': V['poster_main'], 'sub': f"{P['product']}のカスタマイズを2日で", 'badge': f"2日シリーズ 第{P['no']}弾", 'file': f'{Q}/h3-2d-{slug}-b-8s.mp4'},
}
old = D / 'pv.json'
if old.exists():
    o = json.load(open(old, encoding='utf-8'))
    if o.get('narration', {}).get('file') and o['narration'].get('reading') == V['reading']:
        pv['narration']['file'] = o['narration']['file']
json.dump(pv, open(old, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
(D / 'h3_a_prompt.txt').write_text(V['h3_a'].strip() + '\n', encoding='utf-8')
(D / 'h3_b_prompt.txt').write_text(V['h3_b'].strip() + '\n', encoding='utf-8')
print('完了', slug, '→ 次: make_blog.py / h3_enqueue.py / narr.py / wait_build.sh')

#!/usr/bin/env python3
"""ログインが置き場ごとに混ざらないようにする直しを、同じ形で入れる（2026-12-26）。入れたあとは check_places.py で確かめる。"""
import re
from pathlib import Path
W = Path(__file__).resolve().parents[2]
FN = '''/** この置き場を表す印。同じドメインに会社ごとにいくつも置いたとき、ログインが混ざらないように使う。 */
function {p}_place_id() {{ return hash('sha256', __DIR__); }}

/** 別の置き場で作られたログインは使わない（元のログインは消さずに、新しい空のセッションに替える）。 */
function {p}_session_place() {{
    if (isset($_SESSION['{p}_place']) && $_SESSION['{p}_place'] === {p}_place_id()) {{ return; }}
    if (!empty($_SESSION)) {{ session_regenerate_id(false); $_SESSION = array(); }}
    $_SESSION['{p}_place'] = {p}_place_id();
}}

'''
# 製品: (ファイル, 接頭辞, Cookie の名前, 関数を足す場所の目印, session_start の書き方)
T = [
 ('kaima/public/kaima.php', 'ka', 'KAIMASESSID', 'function ka_session_start() {'),
 ('kaimom/public/kaimom.php', 'km', 'KAIMOMSESS', "session_name('KAIMOMSESS');"),
 ('kcaldav/public/kcaldav.php', 'kc', 'KCALWEB', 'function kc_web_start_session() {'),
 ('kcheckit/public/kcheckit_auth.php', 'kchk', 'KCHKSESSID', '/** セッションを開始する。モードによって担当が違う。 */'),
 ('kcrmagent/public/kcrmagent.php', 'kca', 'KCASESSID', 'function kca_session_start() {'),
 ('kfileshare/public/kfileshare.php', 'kfs', 'KFSSESS', "if (PHP_SAPI === 'cli') {"),
 ('kkintai/public/kkintai.php', 'kk', 'KKSESSID', 'function kk_session_start() {'),
 ('kkintai-hoiku/public/kkintai_hoiku.php', 'kk', 'KKHSESSID', 'function kk_session_start() {'),
 ('klchatbot/public/klchatbot.php', 'klc', 'KLCSESSID', 'function klc_session_start() {'),
 ('kmemo/public/kmemo.php', 'km', 'KMEMOSESSID', 'function km_session_start() {'),
 ('kvgwc/public/kvgwc_auth.php', 'kv', 'KVGWCSESSID', 'function kv_session_start() {'),
 ('kvgw/public/kvgwc_auth.php', 'kv', 'KVGWCSESSID', 'function kv_session_start() {'),
]
for f, p, name, mark in T:
    q = W / f; s = q.read_text(encoding='utf-8')
    if '_session_place()' in s: print('済み', f); continue
    assert s.count(mark) == 1, (f, 'mark', s.count(mark))
    old = "session_name('%s');" % name; assert s.count(old) == 1, f
    i = s.index(old); m = re.compile(r'(@?)session_start\(\);').search(s, i); assert m and m.start() - i < 1600, f
    line = s[s.rfind('\n', 0, m.start()) + 1:m.start()]
    tail = ' %s_session_place();' % p if line.strip() else '\n' + line + '%s_session_place();' % p
    s = s[:i] + "session_name('%s' . substr(%s_place_id(), 0, 12));" % (name, p) + s[i + len(old):m.end()] + tail + s[m.end():]
    s = s.replace(mark if mark != old else "session_name('%s' ." % name, FN.format(p=p) + (mark if mark != old else "session_name('%s' ." % name), 1)
    q.write_text(s, encoding='utf-8'); print('直した', f)

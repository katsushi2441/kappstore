#!/usr/bin/env python3
"""同じドメインに1つの製品を2社分（/a/ と /b/）置き、ログインが混ざらないかを確かめる（2026-12-26）。

  /usr/bin/python3 kappstore/scripts/check_places.py [--old] [--log フォルダ] [製品 ...]

--old は git の HEAD の版、付けなければ手元の版（まだ commit していない直しも入る）を試す。
設定は *_config.php.example から見本を作る。本物の *_config.php・データは写さない・開かない。
"""
import argparse, http.cookiejar, os, re, shutil, socket, subprocess, sys, tempfile, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path

W = Path(__file__).resolve().parents[2]

def h(p): return subprocess.run(['php', '-r', 'echo password_hash($argv[1], PASSWORD_BCRYPT);', p], capture_output=True, text=True).stdout
def setdef(s, k, v):
    n, c = re.subn(r"(?m)^\s*define\('%s',\s*'[^']*'\);" % k, lambda m: "define('%s', '%s');" % (k, v), s)
    return n if c else s + "\ndefine('%s', '%s');\n" % (k, v)
def plain(key): return lambda s, p: setdef(s, key, p)
def hashed(key): return lambda s, p: setdef(s, key, h(p))
def klc(s, p): return setdef(setdef(s, 'KLC_AUTH', 'password'), 'KLC_PASSWORD', p)
def kcal(s, p): return s.replace("'password_hash' => ''", "'password_hash' => '%s'" % h(p), 1).replace("'kojima' =>", "'info' =>", 1)
def kmemo(s, p): return s.replace("return array(", "return array('info' => '%s'," % h(p), 1)

# 製品: (入口, 設定の見本, 設定の作り方, パスワードの欄, ユーザー名の欄と値)
P = {
 'kaima': ('kaima.php', 'kaima_config', plain('KAIMA_PASSWORD'), 'ka_pw', None),
 'kaimom': ('kaimom.php', 'kaimom_config', plain('KAIMOM_PASSWORD'), 'password', None),
 'kcaldav': ('kcaldav.php', 'kcaldav_config', kcal, 'login_pass', ('login_user', 'info')),
 'kcheckit': ('kcheckit.php', 'kcheckit_config', hashed('KCHK_ADMIN_PASSWORD_HASH'), 'password', None),
 'kcrmagent': ('kcrmagent.php', 'kcrmagent_config', plain('KCA_PASSWORD'), 'kca_pw', None),
 'kfileshare': ('kfileshare.php', 'kfileshare_config', plain('KFS_ADMIN_PASSWORD'), 'pw', None),
 'kkintai': ('kkintai.php', 'kkintai_config', plain('KKINTAI_PASSWORD'), 'kk_pw', None),
 'kkintai-hoiku': ('kkintai_hoiku.php', 'kkintai_hoiku_config', plain('KKINTAI_PASSWORD'), 'kk_pw', None),
 'klchatbot': ('klchatbot.php', 'klchatbot_config', klc, 'klc_pw', None),
 'kmemo': ('kmemo.php', 'kmemo_config', kmemo, 'login_pass', ('login_user', 'info')),
 'kvgwc': ('kvgwc.php', 'kvgwc_config', hashed('KVGWC_PASSWORD_HASH'), 'password', ('login_id', 'admin')),
 'kvgw': ('kvgwc.php', 'kvgwc_config', hashed('KVGWC_PASSWORD_HASH'), 'password', ('login_id', 'admin')),
}

class Form(HTMLParser):
    """パスワード欄のあるフォームの、隠し項目を集める。"""
    def __init__(s, pw): super().__init__(); s.pw = pw; s.cur = None; s.hit = None; s.action = ''
    def handle_starttag(s, t, a):
        a = dict(a)
        if t == 'form': s.cur = {}; s.act = a.get('action') or ''
        elif s.cur is not None and t in ('input', 'button') and a.get('name'):
            if a.get('type') in ('hidden', 'submit') or t == 'button': s.cur[a['name']] = a.get('value') or '1'
            if a['name'] == s.pw and a.get('type') == 'password': s.found = True; s.hit = s.cur; s.action = s.act
    def handle_endtag(s, t):
        if t == 'form': s.cur = None

def port():
    k = socket.socket(); k.bind(('127.0.0.1', 0)); n = k.getsockname()[1]; k.close(); return n

def run(name, old, log):
    entry, conf, make, pwf, user = P[name]; T = Path(tempfile.mkdtemp(prefix='places_')); out = []; ng = 0
    try:
        src = T / 'src'; src.mkdir()
        if old: subprocess.run(['bash', '-c', 'git -C "$1" archive HEAD public | tar x -C "$2"', '_', str(W / name), str(src)], check=True)
        else:
            for f in subprocess.run(['git', '-C', str(W / name), 'ls-files', '-co', '--exclude-standard', 'public'], capture_output=True, text=True).stdout.split('\n'):
                if f and (W / name / f).is_file(): (src / f).parent.mkdir(parents=True, exist_ok=True); shutil.copy(W / name / f, src / f)
        w = T / 'w'
        for x in 'ab':
            shutil.copytree(src / 'public', w / x)
            (w / x / (conf + '.php')).write_text(make((w / x / (conf + '.php.example')).read_text(encoding='utf-8'), 'pw-' + x), encoding='utf-8')
        n = port(); (T / 'sess').mkdir()
        S = subprocess.Popen(['php', '-d', 'session.save_path=' + str(T / 'sess'), '-S', '127.0.0.1:%d' % n, '-t', str(w)], stdout=open(T / 'srv.log', 'w'), stderr=subprocess.STDOUT)
        time.sleep(1); jar = http.cookiejar.CookieJar(); op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
        def get(x, data=None, o=op, q='', hd={}):
            u = q if q.startswith('http') else 'http://127.0.0.1:%d/%s/%s%s' % (n, x, entry, q)
            try: return o.open(urllib.request.Request(u, data=urllib.parse.urlencode(data).encode() if data else None, headers=dict({'Accept': 'text/html'}, **hd)), timeout=30).read().decode('utf-8', 'replace')
            except urllib.error.HTTPError as e: return e.read().decode('utf-8', 'replace')
        def form(b): f = Form(pwf); f.feed(b); return f
        def isin(x, **k):
            b = get(x, **k)
            if re.search(r'(Fatal error|Parse error|Warning:)', b): out.append('NG  PHP のエラー: ' + re.sub('<[^>]*>', '', b)[:200])
            return len(b) > 300 and form(b).hit is None
        def login(x):
            f = form(get(x)); d = dict(f.hit or {}); d[pwf] = 'pw-' + x
            if user: d[user[0]] = user[1]
            get(x, d, q=urllib.parse.urljoin('http://127.0.0.1:%d/%s/%s' % (n, x, entry), f.action or entry))
        def ok(t, got, want):
            nonlocal ng
            if got != want: ng += 1
            out.append(('ok  ' if got == want else 'NG  ') + t)
        no = urllib.request.build_opener()
        ok('入る前は a が閉じている', isin('a'), False)
        login('a'); ok('a に入ると a が開く', isin('a'), True); ok('a に入っても b は開かない', isin('b'), False)
        # Cookie の名前を b に合わせて a のログインを持ち込んでも、サーバー側で止まるか
        jb = http.cookiejar.CookieJar(); urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jb)).open(urllib.request.Request('http://127.0.0.1:%d/b/%s' % (n, entry), headers={'Accept': 'text/html'})).read()
        nb = [c.name for c in jb if 'SESS' in c.name.upper() or 'KCALWEB' in c.name]; vals = [c.value for c in jar if 'SESS' in c.name.upper() or 'KCALWEB' in c.name]
        ok('a のログインを b に持ち込んでも開かない', any(isin('b', o=no, hd={'Cookie': '%s=%s' % (nb[0], v)}) for v in vals) if nb and vals else None, False)
        ok('そのあとも a は入ったまま', isin('a'), True)
        login('b'); ok('b にも別に入れる', isin('b'), True); ok('b に入っても a は入ったまま', isin('a'), True)
        get('a', q='?do=logout' if name == 'kmemo' else '?logout=1'); 
        if name.startswith('kvgw'): get('a', q='?action=logout'); get('a', q='?do=logout')
        ok('a を出ると a は閉じる', isin('a'), False); ok('b は入ったまま', isin('b'), True)
        S.terminate(); S.wait()
        e = [l for l in (T / 'srv.log').read_text(errors='replace').split('\n') if re.search('PHP (Warning|Fatal|Parse|Notice|Deprecated)', l)]
        if e: out.append('PHPの記録 %d件: %s' % (len(e), e[0][-200:]))
    except Exception as e:
        ng += 1; out.append('NG  試験が動かない: %r' % e)
    finally:
        try: S.kill()
        except Exception: pass
        if log: shutil.copytree(T, Path(log) / name, dirs_exist_ok=True)
        shutil.rmtree(T, ignore_errors=True)
    return name, ng, out

if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--old', action='store_true'); a.add_argument('--log'); a.add_argument('products', nargs='*'); a = a.parse_args()
    with ThreadPoolExecutor(4) as ex: R = list(ex.map(lambda n: run(n, a.old, a.log), a.products or list(P)))
    for n, ng, out in R:
        print('== %s: %s' % (n, 'すべて ok' if not ng else 'NG %d件' % ng)); print('\n'.join('   ' + l for l in out if ng or not l.startswith('ok')))
    sys.exit(1 if any(r[1] for r in R) else 0)

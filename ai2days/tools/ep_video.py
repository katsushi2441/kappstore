#!/usr/bin/python3
"""回の定義（kapp_2days_episodes.php）に 'video' を入れる（旧 array( 書式・新 [ 書式の両方・2026-12-06）。
  /usr/bin/python3 tools/ep_video.py <slug> …   … ローカルの定義だけ直す（kurage に PV が出ている回だけ）。送るのは別
deploy_pv.py からも使う。"""
import datetime, os, re, subprocess, sys, urllib.request
PUB = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "public")
EP = os.path.join(PUB, "kapp_2days_episodes.php")
BASE = "https://kurage.exbridge.jp/pv/"


def probe(slug):
    PV = f"/home/kojima/work/kpvgen/outputs/ai-2days-{slug}-pv-40s/ai-2days-{slug}-pv-40s.mp4"
    wh = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", PV]).decode().strip().split(",")
    secs = int(round(float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", PV]).decode())))
    return secs, int(wh[1]) > int(wh[0])


def insert(slug, short, secs, portrait):
    s = open(EP, encoding="utf-8").read()
    v, p = f"ai-2days-{slug}-pv-40s.mp4", f"ai-2days-{slug}-pv-poster.jpg"
    label = f"{short.split('・')[0]}を2日でつくる 紹介動画（約{secs}秒）"
    today = datetime.date.today().isoformat()
    m = re.search(rf"\n    '{re.escape(slug)}' => array\(\n.*?\n    \),\n", s, re.S)
    if m:
        ind, line = "        ", (f"'video' => array('src' => '{BASE}{v}', 'poster' => '{BASE}{p}', 'label' => '{label}'"
                                 + (", 'portrait' => true" if portrait else "") + f", 'date' => '{today}', 'secs' => {secs}),\n")
    else:
        m = re.search(rf"\n  '{re.escape(slug)}' => \[\n.*?\n  \],\n", s, re.S)
        if not m: raise SystemExit(f"回の定義が見つからない: {slug}")
        ind, line = "    ", (f"'video' => ['src' => '{BASE}{v}', 'poster' => '{BASE}{p}', 'label' => '{label}'"
                               + (", 'portrait' => true" if portrait else "") + f", 'date' => '{today}', 'secs' => {secs}],\n")
    block = m.group(0)
    if "'video' =>" in block: return False
    key = f"\n{ind}'need_data' =>"
    if key not in block: raise SystemExit(f"need_data が無い: {slug}")
    nb = block.replace(key, f"\n{ind}{line.rstrip(chr(10))}{key}", 1)
    s = s.replace(block, nb, 1); open(EP, "w", encoding="utf-8").write(s)
    assert subprocess.run(["/usr/bin/php", "-l", EP], capture_output=True).returncode == 0, "php -l NG"
    return True


if __name__ == "__main__":
    import json
    for slug in sys.argv[1:]:
        try:
            urllib.request.urlopen(urllib.request.Request(f"{BASE}ai-2days-{slug}-pv-40s.mp4", method="HEAD"), timeout=30)
        except Exception as e:
            print(slug, "kurage に PV が無い", e); continue
        ep = json.loads(subprocess.check_output(["/usr/bin/php", "-r", f"echo json_encode((require '{EP}')['{slug}']);"]))
        secs, portrait = probe(slug)
        print(slug, "入れた" if insert(slug, ep["short"], secs, portrait) else "入っている")

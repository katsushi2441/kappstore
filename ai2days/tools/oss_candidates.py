"""2日シリーズの「OSSカスタマイズ回」の候補を、Search Console の実クリックで並べる（読み取りのみ）。
使い方: python3 oss_candidates.py [日数=90]
/oss/<slug>/ ・/ai-system/ 等の URL に slug を含むページのクリック・表示を OSS ごとに合算し、
言語（GitHub）・ライセンス・日本語導入キット（~/work/<slug>-kit）の有無を付ける。"""
import json, re, subprocess, sys
from collections import defaultdict
from pathlib import Path
W = Path("/home/kojima/work")
days = sys.argv[1] if len(sys.argv) > 1 else "90"
cat = {e["slug"]: e for e in json.load(open(W / "kpayload/data/oss-catalog-harvested.json"))}
for e in json.load(open(W / "kpayload/data/oss-catalog.json")):
    cat.setdefault(e["slug"], e)
kits = {p.name[:-4] for p in W.glob("*-kit") if p.is_dir()}
agg = defaultdict(lambda: [0.0, 0.0])
for site in ("https://kurage.exbridge.jp/", "https://exbridge.jp/"):
    out = subprocess.run([sys.executable, str(W / "googleads/gsc_query.py"), site, days, "page", "", "--type", "web", "--top", "25000"],
                         capture_output=True, text=True, cwd=W / "googleads").stdout
    for ln in out.splitlines():
        m = re.search(r"クリック\s*([\d.]+)\s+表示\s*([\d.]+).*?(https?://\S+)", ln)
        if not m: continue
        c, i, url = float(m.group(1)), float(m.group(2)), m.group(3)
        mm = re.search(r"/(?:oss|ai-system|saas)/([a-z0-9-]+)", url)
        slugs = [mm.group(1)] if mm and mm.group(1) in cat else [k for k in kits if k in url]
        for s in slugs:
            agg[s][0] += c; agg[s][1] += i
rows = sorted(agg.items(), key=lambda kv: (-kv[1][0], -kv[1][1]))
print(f"# 直近{days}日 web  クリック 表示  slug  言語  ライセンス  キット")
for s, (c, i) in rows[:60]:
    e = cat.get(s, {})
    print(f"{c:6.0f} {i:8.0f}  {s:22s} {str(e.get('language','?')):12s} {str(e.get('license','?'))[:14]:14s} {'キット有' if s in kits else ''}")

#!/usr/bin/env python3
"""出品の説明文（summary・body）を読む／書き換える。

使い方:
  python3 scripts/listing_text.py get <outdir> <id> [<id> ...]
      台帳 apps.json を <outdir>/apps.json.before に退避し、
      各 id の summary・body・seo_desc を <outdir>/<id>.summary.txt / <id>.body.md / <id>.seo.txt に書き出す。
  python3 scripts/listing_text.py put <outdir> <id> [<id> ...] [--go]
      <outdir> の summary/body を台帳に入れる。--go が無ければ差分の字数だけ出す。
      送る直前に台帳を読み直し、before と同じことを確かめてから apps.json.new → 名前の付け替え。
- 認証情報は aixec/.env の FTP_HOST / FTP_USER / FTP_PASS（表示しない）。
"""
import ftplib, io, json, os, sys

REMOTE = "/web/kappstore_exbridge_jp/kapp_data"


def load_env(path="/home/kojima/work/aixec/.env"):
    env = {}
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def connect():
    e = load_env()
    ftp = ftplib.FTP(e["FTP_HOST"], timeout=60)
    ftp.login(e["FTP_USER"], e["FTP_PASS"])
    return ftp


def get(ftp, path):
    buf = io.BytesIO()
    ftp.retrbinary("RETR " + path, buf.write)
    return buf.getvalue()


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    go = "--go" in sys.argv
    if len(args) < 3 or args[0] not in ("get", "put"):
        sys.exit(__doc__)
    cmd, outdir, ids = args[0], args[1], args[2:]
    os.makedirs(outdir, exist_ok=True)
    ftp = connect()
    raw = get(ftp, REMOTE + "/apps.json")
    d = json.loads(raw)
    apps = {a["id"]: a for a in d["apps"]}
    for i in ids:
        if i not in apps:
            sys.exit("台帳にありません: " + i)
    if cmd == "get":
        open(os.path.join(outdir, "apps.json.before"), "wb").write(raw)
        for i in ids:
            a = apps[i]
            open(os.path.join(outdir, i + ".summary.txt"), "w", encoding="utf-8").write(a.get("summary", ""))
            open(os.path.join(outdir, i + ".body.md"), "w", encoding="utf-8").write(a.get("body", ""))
            open(os.path.join(outdir, i + ".seo.txt"), "w", encoding="utf-8").write(a.get("seo_desc", ""))
            print(i, a.get("name"), "summary", len(a.get("summary", "")), "body", len(a.get("body", "")))
        return
    before = open(os.path.join(outdir, "apps.json.before"), "rb").read()
    if raw != before:
        sys.exit("台帳が get のあとに変わっています。get からやり直してください。")
    n = len(d["apps"])
    for i in ids:
        a = apps[i]
        s = open(os.path.join(outdir, i + ".summary.txt"), encoding="utf-8").read().strip()
        b = open(os.path.join(outdir, i + ".body.md"), encoding="utf-8").read()
        print(i, a.get("name"), "summary", len(a.get("summary", "")), "→", len(s), "body", len(a.get("body", "")), "→", len(b))
        a["summary"], a["body"] = s, b
        sp = os.path.join(outdir, i + ".seo.txt")   # 検索結果の説明文（seo_desc）。get で書き出したときだけ
        if os.path.exists(sp):
            sd = open(sp, encoding="utf-8").read().strip()
            if sd != a.get("seo_desc", ""):
                print("   seo_desc", len(a.get("seo_desc", "")), "→", len(sd))
            if sd or "seo_desc" in a:
                a["seo_desc"] = sd
        # 記事の URL は /vibeblog/ が正本（github.io は出さない）
        du = a.get("demo_url", "")
        if du.startswith("https://katsushi2441.github.io/vwork/articles/"):
            a["demo_url"] = du.replace("https://katsushi2441.github.io/vwork/articles/", "https://exbridge.jp/vibeblog/")
            print("   demo_url →", a["demo_url"])
        dp = os.path.join(outdir, i + ".demo.txt")   # デモの URL を替えるときだけ置く（1行・https のみ）
        if os.path.exists(dp):
            nd = open(dp, encoding="utf-8").read().strip()
            if nd.startswith("https://") and nd != a.get("demo_url", ""):
                print("   demo_url", a.get("demo_url", ""), "→", nd)
                a["demo_url"] = nd
    if not go:
        print("（--go で送ります）")
        return
    new = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    json.loads(new)
    assert len(json.loads(new)["apps"]) == n
    open(os.path.join(outdir, "apps.json.after"), "wb").write(new)
    ftp.storbinary("STOR " + REMOTE + "/apps.json.new", io.BytesIO(new))
    if ftp.size(REMOTE + "/apps.json.new") != len(new):
        sys.exit("送った大きさが合いません。apps.json はそのままです。")
    ftp.rename(REMOTE + "/apps.json.new", REMOTE + "/apps.json")
    print("台帳:", n, "件のまま・書き換えました")


if __name__ == "__main__":
    main()

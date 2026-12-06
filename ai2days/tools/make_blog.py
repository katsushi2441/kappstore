#!/usr/bin/env python3
"""2日シリーズの回の紹介記事（vwork/blog）を、回の定義（kapp_2days_episodes.php）と <slug>/blog.json から作る（第12弾から・2026-12-05）。
  /usr/bin/python3 tools/make_blog.py <slug>   → vwork/blog/<file>.md と blog/assets/<date>-ai-2days-<slug>/ の画像
blog.json: file・date・title・title_aixsns・title_hatena・title_blogger・tags・seo_title・head_keyword・og_stat_label・intro（段落の配列）・
  base_note（「土台にするのは…」の後ろの文）・demo（デモの URL と入り方の文）・ai（「AI から使えるところまで作る」の段落の配列）・
  extra_faq（[問,答] の配列・回の FAQ の後ろに足す）・related（最後の段落）。PV ができたら video: true で動画を入れる。"""
import json, os, shutil, subprocess, sys
from pathlib import Path
slug = sys.argv[1]
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.join(os.path.dirname(HERE), "public")
ep = json.loads(subprocess.check_output(["/usr/bin/php", "-r", f"echo json_encode((require '{PUB}/kapp_2days_episodes.php')['{slug}']);"]))
b = json.load(open(os.path.join(HERE, slug, "blog.json"), encoding="utf-8"))
no, prod, ref = ep["no"], ep["product"], f"#ref=vibeblog-2days-{slug}"
page = f"https://kappstore.exbridge.jp/ai-2days-{slug}{ref}"
adir = f"{b['date']}-ai-2days-{slug}"
A = f"/home/kojima/work/vwork/blog/assets/{adir}"; os.makedirs(A, exist_ok=True)
q = lambda s: '"' + s.replace('"', '\\"') + '"'
L = ["---", f"title: {q(b['title'])}", f"title_aixsns: {q(b['title_aixsns'])}", f"title_hatena: {q(b['title_hatena'])}",
     f"title_blogger: {q(b['title_blogger'])}", "tags: [" + ", ".join(b["tags"] + ["2日でつくるAI業務システム"]) + "]",
     f"description: {q(ep['desc'].replace('・税別10万円', ''))}", f"seo_title: {q(b['seo_title'])}", f"head_keyword: {q(b['head_keyword'])}",
     f"og_stat: {q(b['head_keyword'])}", f"og_stat_label: {q(b['og_stat_label'])}", 'og_stat_note: "株式会社エクスブリッジ（名古屋）"',
     f"date: {b['date']}", "layout: default", f"permalink: /blog/{b['file']}.html", "---", "", "名古屋でシステム開発をしている小嶋です。", ""]
L += [p + "\n" for p in b["intro"]]
L += [f"- [{ep['short']}を2日でつくる（第{no}弾のページ）]({page})",
      f"- [2日(8時間)でエンジニアと一緒につくる AI業務システム（シリーズの一覧）](https://kappstore.exbridge.jp/ai-2days{ref})", ""]
if b.get("video"):
    _pv = json.loads((Path(__file__).resolve().parents[1] / slug / "pv.json").read_text(encoding="utf-8"))
    _mw = "360px" if _pv.get("height", 0) > _pv.get("width", 1) else "960px"   # 縦長（12/5〜）は細く中央に
    L += [f'<div style="width:100%;max-width:{_mw};margin:16px auto;border-radius:10px;overflow:hidden;background:#f6f5f0">',
          f'  <video src="https://kurage.exbridge.jp/pv/ai-2days-{slug}-pv-40s.mp4" poster="https://kurage.exbridge.jp/pv/ai-2days-{slug}-pv-poster.jpg" controls playsinline preload="metadata" style="display:block;width:100%;height:auto"></video>',
          "</div>", "", f"第{no}弾の紹介動画です（音声が出ます）。", ""]
L += ["## こんなことで困っていませんか", ""] + [f"**{t}。** {d}\n" for t, d in ep["pains"]]
# OSS をカスタマイズする回（第51弾 leantime〜・2026-12-06）は当社の製品ではないので、base_line・ai_heading・need_ai を blog.json で上書きする（need_ai が "" なら AI のアカウントの行を出さない）
L += ["## 2日で手に入るもの", "", b.get("base_line", f"土台にするのは、当社の [{prod}](https://kappstore.exbridge.jp/app.php?id={ep['app']}{ref}) です。") + b['base_note'], ""]
L += [f"{i}. **{t}**：{d}" for i, (t, d) in enumerate(ep["gets"], 1)] + ["", f"## {prod} の画面", "", b["demo"], ""]
for img, t, d in ep["shots"]:
    fn = os.path.basename(img); shutil.copy(os.path.join(PUB, img), os.path.join(A, fn))
    L += [f"![{prod}の{t}。{d.split('。')[0]}。](assets/{adir}/{fn})", "", f"**{t}**：{d}", ""]
L += [f"## {b.get('ai_heading', 'AI から使えるところまで作る')}", ""] + [p + "\n" for p in b["ai"]]
L += ["## 2日間の進め方", "", "仕様書を先に固めるのではなく、バイブコーディングで開発します。エンジニアが AI に指示を出し、AI に作らせた設定や画面を御社のデータで動かして、「ここはこうしたい」をその場で直していきます。持ち帰って作らないので、どう作ったかが全部見えます。", ""]
for d, t, x in ep["days"]:
    L += [f"### {d}　{t}", "", x, ""]
L += ["## 用意していただくもの", "", f"- **データ**：{ep['need_data']}", f"- **置き場所**：{ep.get('need_place', 'ホームページのレンタルサーバー（PHP 8.3）、いまお使いのサーバー、新しく用意する Linux のマシンのどれか。')}",
      *([] if b.get("need_ai") == "" else [b.get("need_ai", "- **AI のアカウント**：Claude など、MCP に対応した AI の有料プラン。御社のアカウントでつなぐので、使い方が社内に残ります。")]), "",
      f"対象は愛知県内の会社さまです（名古屋市外は Zoom を中心に対応）。料金と、2日で手に入るものの細かい中身は、[第{no}弾のページ]({page})に書いています。", "", "## よくある質問", ""]
for qq, a in ep["faq"] + b.get("extra_faq", []) + [["バイブコーディングで開発するとは、どういうことですか？", "AI に指示を出してプログラムを書かせ、動く画面を見ながらその場で直していく開発のしかたです。エンジニアが御社と一緒に画面を見ながら AI に指示を出すので、仕様書を先に固めなくても、御社の業務に合った形にその場で近づけられます。"]]:
    L += [f"### {qq}", "", a, ""]
L += [b["related"]]
out = f"/home/kojima/work/vwork/blog/{b['file']}.md"
open(out, "w", encoding="utf-8").write("\n".join(L).rstrip() + "\n")
print("→", out, len("\n".join(L)), "字")

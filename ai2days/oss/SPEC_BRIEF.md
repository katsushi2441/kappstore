# OSS カスタマイズ回の spec.json を書く手順（エージェント向け・2026-12-06）

「2日(8時間)でエンジニアと一緒につくる AI業務システム」シリーズ（https://kappstore.exbridge.jp/ai-2days ・税別10万円・愛知県内・1日4時間×2日）に、
**当社の日本語導入キットがある OSS を、お客様の要件に合わせて日本語で導入・カスタマイズする回**を足していく。
第51弾 leantime・第52弾 zammad・第53弾 vikunja が出来上がった見本。あなたの仕事は、割り当てられた OSS ごとに
`/home/kojima/work/kappstore/ai2days/<slug>/spec.json` を1つ書くことだけ。

## 必ず読む見本
- `/home/kojima/work/kappstore/ai2days/vikunja/spec.json` … **この形のまま書く**（キーも並びも同じ）
- `/home/kojima/work/kappstore/public/kapp_2days_episodes.php` の `'leantime' =>` と `'zammad' =>` … 文の調子の見本
- `/home/kojima/work/kappstore/ai2days/zammad/blog.json` … blog の見本
- `/home/kojima/work/kappstore/ai2days/tools/oss_episode.py` の冒頭 docstring … spec の各キーの意味

## 材料（事実はここからだけ取る）
- キット: `/home/kojima/work/<名前>-kit/`（README.md・docs/）、販売物: `<名前>-kit-sales/summary.txt`・`body.md`、補助リポジトリ `<名前>-jp/` があることも。
  フォルダ名は `ls /home/kojima/work | grep -i <名前>` で探す。
- 画面のスクリーンショット: `<名前>-kit/outputs/shots/`・`<名前>-jp/outputs/`・`<名前>-kit-sales/pv/caps/`・`<名前>-kit/docs/img` など。
  `find /home/kojima/work/<名前>* -name "*.png" -size +20k | grep -v node_modules` で探し、**Read で中身を見て**選ぶ。
- kappstore の出品 id: `/home/kojima/work/kappstore/ai2days/oss/kits_20261206.json`

## 守ること（ユーザーの決まり。破ると叱られる）
- **数字・版・訳の割合・メモリ・起動時間などは、キットの docs に書いてある実測値だけ**。書いていない数字を作らない。推測で機能を足さない。
- ライセンスは **キットに書いてある本当のライセンス**で書く（AGPL・GPL・MIT・Apache・独自など）。FAQ の「ソースを公開しないといけませんか？」は
  そのライセンスに合わせて正しく書く（MIT/Apache なら公開義務は無い、GPL は配布するとき、AGPL は社外の人に使わせるとき、など）。分からなければ書かない。
- 「題材」「持ち帰る」と書かない（2日で**手に入る**もの）。「無料で使える」を売りにしない（本体の利用料はかからない、と事実として書くのは可）。
- 価格は税別10万円だけ。キットの価格は書かない。
- 人が口で言う長さの文で。短い断定の連発・言い換えの重ね書きをしない。英語の見出しを使わない。
- 画面は**当社が撮った実画面だけ**。作らない・合成しない。画面の説明文は、画面に写っているものだけを書く（Read で確かめる）。
- `php.seo_title` は全角32字以内。先頭は OSS の名前（例「◯◯を日本語で導入・カスタマイズ｜2日で御社の要件に」）。
- `php.app` は kits_20261206.json の id。`php.no` は割り当ての番号。`php.no_demo` は true。
- `php.shots` の1つ目は**元の画像の絶対パス**（スクリプトがコピーする）。4枚が基本。3枚しか無ければ3枚でよい。
- `caps` は PV（縦1080×1920）に置く4枚。`box` は元画像から**文字が読める大きさになる範囲**を切り出す（横幅が広すぎると字が潰れる。
  目安は元画像の横 600〜1000px 分）。同じ画像を別の範囲で2回使ってもよい。
- `links.rx` は **その OSS の名前（英字は `(?<![A-Za-z])name(?![A-Za-z])` で囲む）と、その OSS 固有の語だけ**。
  「タスク管理」「問い合わせ」「CRM」のような一般語は入れない（既存の回の誘導を奪う）。
- `blog.file` は `2026-12-06-<slug>-nihongo-customize-2days`、`blog.date` は `2026-12-06`。
- `blog.related` の解説ページのリンクは、`curl -s -o /dev/null -w "%{http_code}"` で **200 を確かめたもの**だけ
  （候補: `https://exbridge.jp/ai-system/<slug>/`・`https://kurage.exbridge.jp/oss/<slug>/`・`https://exbridge.jp/vibeblog/` の解説記事）。
  vibeblog 内の記事は相対パス（`2026-09-03-xxx.html`）で書く。シリーズ説明への1文（`2026-12-03-ai-gyomu-system-2days.html`）は見本どおり入れる。
- `blog.base_line` のリンクは `https://kappstore.exbridge.jp/app.php?id=<id>#ref=vibeblog-2days-<slug>`。
- `pv.reading` はナレーション（約25秒・ひらがな寄り・OSS 名はカタカナ読み）。`pv.must_hear` は reading の中の聞き取りやすい日本語2語。
  `pv.telops` は6つ（[main, sub]）、見本と同じ流れ（悩み→日本語で御社のサーバーに→設計→要件に合わせて直す→機能→2日で使える形に）。
- `pv.h3_a`・`pv.h3_b` は映像生成の英語の指示（見本と同じ書式。その OSS を使う業種・職場の日本人。文字・ロゴ・字幕なし。b はクラゲの光が浮かぶ朝の場面）。

## やってよいこと・いけないこと
- 書いてよいのは `/home/kojima/work/kappstore/ai2days/<slug>/spec.json` と、確認のための `<slug>/caps/` だけ。
- 確認: `cd /home/kojima/work/kappstore/ai2days && /usr/bin/python3 tools/oss_episode.py <slug> --check` が OK、
  `... <slug> --preview` で caps を作り、**Read で4枚とも字が読めるか見る**。
- **`--check`/`--preview` を付けずに oss_episode.py を実行しない**（共有のファイルを書き換える。組み立ては親がやる）。
- kapp_2days_episodes.php・ai2days.ts など他のファイルを編集しない。git commit・FTP・公開をしない。
- 画面が1枚も無い OSS は spec.json を書かずに「画面なし」と報告する。

## 報告
OSS ごとに1行: slug・番号・`--check` の結果・画面の枚数・気になった点（材料に無くて書けなかったこと等）。

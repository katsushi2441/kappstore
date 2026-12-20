#!/usr/bin/env bash
# 化学物質ページ（/busshitsu/）の元の一覧を、製品リポジトリから写す（読むだけ・製品リポジトリには書かない）。2026-12-21
#   kprtr/public/kprtr_substances.php … 化管法の第一種・第二種指定化学物質（政令番号・管理番号・特定第一種）
#   kkagaku/public/kkagaku_list.php   … 安衛法のラベル表示・SDS 交付の義務の対象物（安衛令 別表第3 第1号・別表第9・安衛則 別表第2）
# 製品の一覧が作り直されたら、これを流して busshitsu_src/ を commit し、deploy する。
set -euo pipefail
cd "$(dirname "$0")/.."
cp /home/kojima/work/kprtr/public/kprtr_substances.php public/busshitsu_src/kprtr_substances.php
cp /home/kojima/work/kkagaku/public/kkagaku_list.php public/busshitsu_src/kkagaku_list.php
( cd /home/kojima/work/kprtr && git log -1 --format='kprtr %h %cs' -- public/kprtr_substances.php ) > public/busshitsu_src/VERSION.txt
( cd /home/kojima/work/kkagaku && git log -1 --format='kkagaku %h %cs' -- public/kkagaku_list.php ) >> public/busshitsu_src/VERSION.txt
cat public/busshitsu_src/VERSION.txt

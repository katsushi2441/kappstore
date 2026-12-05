#!/usr/bin/env python3
"""第22弾 Kurage Architect の撮影用に、架空の会社の要件定義を1件、空の DB に入れる（2026-12-05）。
karchitect の venv で、KARCHITECT_DB=<空のDB> を付けて動かす。本番の DB には触らない。
  KARCHITECT_DB=/tmp/x.db /home/kojima/work/karchitect/.venv/bin/python seed.py <owner>"""
import sys
sys.path.insert(0, "/home/kojima/work/karchitect")
from app.db import init_db, create_project, save_project, add_message, parse_requirements
from app.documents import build_markdown
from app.models import ProjectCreate, Requirements
owner = sys.argv[1]
init_db()
row = create_project(owner, ProjectCreate(name="部品の受注・出荷管理システム", initial_idea="FAXと電話で受けている部品の注文を、受注から出荷まで1つの画面で追えるようにしたい"))
R = Requirements(
    project_name="部品の受注・出荷管理システム",
    summary="FAX・電話・メールで受けている部品の注文を1つの台帳にまとめ、受注から出荷・請求までの状態を、営業と倉庫が同じ画面で追えるようにする。",
    purpose="注文の受け漏れと、出荷日の問い合わせへの回答の遅れをなくす。",
    background="注文はFAXと電話で受け、Excelの受注表に手で写している。出荷日を聞かれるたびに倉庫へ電話で確認している。",
    target_users=["営業事務（受注の入力・出荷日の回答）", "倉庫の担当（出荷の準備と記録）", "営業（取引先からの問い合わせ）"],
    in_scope=["受注の登録（FAXの写しを添付）", "受注ごとの状態（受付・在庫確認・出荷準備・出荷済み・請求済み）", "出荷予定日と出荷実績の記録", "取引先ごとの受注の一覧"],
    out_of_scope=["会計ソフトへの仕訳の自動連携（CSVの書き出しまで）", "取引先が自分で注文を入れる画面"],
    functional_requirements=[
        {"id": "FR-1", "title": "受注を登録する", "description": "取引先・品番・数量・希望納期を入れ、FAXの写しを添付して登録する。", "priority": "P0", "acceptance_criteria": ["品番は商品マスタから選べる", "希望納期の空欄は登録できない"], "status": "confirmed"},
        {"id": "FR-2", "title": "受注の状態を進める", "description": "受付→在庫確認→出荷準備→出荷済み→請求済みの順に状態を進める。", "priority": "P0", "acceptance_criteria": ["誰がいつ進めたかが残る"], "status": "confirmed"},
        {"id": "FR-3", "title": "出荷予定日を答える", "description": "取引先と注文番号から、出荷予定日と今の状態をすぐ引ける。", "priority": "P0", "acceptance_criteria": ["取引先名の一部で探せる"], "status": "draft"},
        {"id": "FR-4", "title": "受注の一覧をCSVで書き出す", "description": "月ごと・取引先ごとの受注をCSVで書き出し、会計ソフトに取り込む。", "priority": "P1", "acceptance_criteria": [], "status": "draft"},
    ],
    non_functional_requirements=[{"category": "運用", "requirement": "社内のサーバーで動かす", "target": "社外のクラウドに注文データを置かない", "priority": "P0"}],
    data_entities=[
        {"name": "受注", "purpose": "1件の注文。取引先・品番・数量・希望納期・状態", "key_fields": ["注文番号"]},
        {"name": "取引先", "purpose": "注文をくれる会社と担当者", "key_fields": ["取引先コード"]},
        {"name": "商品", "purpose": "品番・品名・単価", "key_fields": ["品番"]},
        {"name": "出荷", "purpose": "出荷予定日・出荷日・送り状番号", "key_fields": ["注文番号"]},
    ],
    constraints=["今の Excel の受注表（3年分）を取り込む", "倉庫ではタブレットで使う"],
    decisions=[
        {"id": "D-1", "topic": "置き場所", "decision": "社内の Linux サーバーに置く", "rationale": "注文データを社外に出さない", "status": "confirmed"},
        {"id": "D-2", "topic": "請求", "decision": "請求書は今の会計ソフトで作り、このシステムはCSVを書き出すまで", "status": "confirmed"},
    ],
    open_questions=[
        {"id": "Q-1", "question": "1つの注文を分けて出荷する（分納）ことはありますか？ある場合、請求は出荷ごとですか、注文ごとですか？", "category": "業務", "importance": "blocking"},
        {"id": "Q-2", "question": "在庫の数はこのシステムで持ちますか、それとも今の在庫表を見に行きますか？", "category": "データ", "importance": "blocking"},
        {"id": "Q-3", "question": "出荷予定日を取引先にメールで知らせる必要はありますか？", "category": "機能", "importance": "important"},
        {"id": "Q-4", "question": "受注の取り消しは、誰が承認しますか？", "category": "権限", "importance": "important"},
        {"id": "Q-5", "question": "倉庫のタブレットは何台ですか？", "category": "運用", "importance": "optional"},
    ],
    architecture={"style": "社内Webアプリ", "frontend": "ブラウザ（PC・タブレット）", "backend": "PHP", "database": "MySQL", "infrastructure": "社内のLinuxサーバー", "authentication": "社員ごとのログイン"},
    stage="specify", revision=6,
)
save_project(owner, row["id"], R, build_markdown(R))
for role, text in [
    ("user", "FAXと電話で受けている部品の注文を、受注から出荷まで1つの画面で追えるようにしたい"),
    ("assistant", "受注から出荷までを1つの台帳で追う形で整理します。まず、今いちばん困っていることを教えてください。受け漏れですか、それとも出荷日の問い合わせへの回答ですか？"),
    ("user", "出荷日を聞かれるたびに倉庫に電話していて、すぐ答えられないのが一番困っています"),
    ("assistant", "では「取引先と注文番号から、出荷予定日と今の状態をすぐ引ける」を最優先の機能要件（FR-3）に入れました。次に、1つの注文を分けて出荷する（分納）ことはありますか？請求の単位が変わるので、先に決めておきたい点です。"),
]:
    add_message(owner, row["id"], role, text)
print(row["id"])

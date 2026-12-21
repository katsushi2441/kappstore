# kappstore — Kurage App Store

**AIが設置できる業務システムのダウンロード販売。** <https://kappstore.exbridge.jp/>

デモを触ってから買い、買ったらダウンロードした一式をAIエージェント（Claude Code など）に
渡すだけで設置まで進められる、という買い方のお店です。

```
Claude Codeが探す → デモURLを人間に渡す → 人間が触る → 人間が決済
                                                    → DLしてAIが設置・構築
```

決済のところだけ人間が承認するので、KYCの要る決済代行のアカウント作成をエージェントに
やらせる必要がありません。

## 構成

heteml の素のPHPだけで動きます。**常駐プロセスもDBもポートも使いません。**

| ファイル | 役割 |
|---|---|
| `public/index.php` | アプリ一覧（トップ）。検索つき |
| `public/app.php` | アプリ詳細。デモ導線と購入導線 |
| `public/order.php` | 注文・決済。請求書PDF／銀行振込／PayPal |
| `public/download.php` | ダウンロード配布。購入判定はここだけ |
| `public/register.php` | 出品登録・編集（承認済み販売店のみ） |
| `public/sellers.php` | 販売店一覧・登録・審査 |
| `public/orders.php` | 購入履歴・再ダウンロード |
| `public/kapp_lib.php` | 台帳（販売店・アプリ・注文） |
| `public/kapp_ui.php` | 共通のガワとCSS |
| `public/kapp_invoice.php` | 請求書PDF生成（外部ライブラリ非依存） |

データは `public/kapp_data/*.json` に flock 付きで書きます。配布ファイルは
`public/kapp_data/files/` に置き、`.htaccess` でWebから直接読めないようにして、
`download.php` の購入判定を必ず通します。

## 継承しているもの

- **注文フロー** — `kurage_web/vibe-prototype.php`
- **請求書PDF** — `kurage_web/vibe_invoice.php`（PDFの組み方を直したら両方に反映）
- **認証** — `kurage_web/auth_common.php` をそのまま配置。OAuth自体は
  `aiknowledgecms.exbridge.jp` が受け持ち、セッションCookieが `.exbridge.jp` で
  共有されるため、**この配下に X の鍵は置きません**
- **配色・部品** — Kurage シリーズ共通のトークン

## 取次店の AI の入口（MCP・2026-12-21）

取次店（販売代理店）は、自分のサイトに商品を並べて紹介します。価格は売れるたびに上がるので、
手で写したページはすぐ古くなります。取次店の AI が <https://kappstore.exbridge.jp/mcp> につなぐと、
商品・価格・残り本数・紹介リンク・自分の成約を、いつでも最新で読めます。

| ファイル | 役割 |
|---|---|
| `public/mcp.php` | 入口。POST は MCP（Streamable HTTP・JSON で1回返す）、ブラウザの GET は案内と鍵の表示 |
| `public/kapp_mcp.php` | 中身（鍵・道具5つ・JSON-RPC） |
| `scripts/check_mcp.php` | 一時の台帳を作り、内蔵サーバーで本当に HTTP で叩く確認（65項目） |

- **読むだけ**。注文・価格・台帳は変えられない。成約の一覧にお客様の名前・連絡先は出さない。
- 道具: `kapp_program`（条件）・`kapp_products`（一覧）・`kapp_product`（1件）・`kapp_services`（受託制作のプラン）・`kapp_referral_link`（紹介リンク）・`kapp_my_sales`（自分の成約）。
  後ろの2つは取次店の鍵が要る。`kapp_services` は、鍵があるとその取次店の率と紹介リンクも返す。
- **受託制作（30%の商材）は kurage 側が正**。プランと価格は `../kurage_exbridge_jp/vibe_plans.php` をそのまま読み、注文と支払いの記録は
  `vibe_data/orders.json`・`agent_payouts.json` を読むだけ（kurage 側も、この店の注文台帳を同じように読んでいる）。
  率は取次店の種別とプランで違う（特約店は制作50%・保守0% など）ので、鍵の持ち主の条件で引く。価格や率をここに写さない。
- 鍵は「<𝕏のID>.<HMAC>」で、台帳に持たない（代理店の台帳は kurage 側が正）。取扱中の取次店が 𝕏 でログインして `/mcp` を開くと出る。
  取扱中でなくなると通らなくなる。秘密は `kapp_config.php` の `KAPP_MCP_SECRET`（替えると全員の鍵が替わる）。
- 鍵の渡し方は `X-Kapp-Key` ヘッダーか `?key=`。**heteml のこの契約の PHP 8.3（FastCGI）には `Authorization` ヘッダーが届かない**
  （`SetEnvIf`・`RewriteRule` の `E=` のどちらでも届かなかった。2026-12-21 実測）。
- 手数料の率・紹介リンクの決まりは `kapp_lib.php` の値をそのまま使う（ここで別の計算を持たない）。

## 保守サービス（/helpdesk/）と販売代理店（2026-12-21）

`/helpdesk/` は製品 Kurage Help（`../khelp/helpdesk/`）で、代理店の仕組みを持たない（2026-12-17 の分担: 手数料の精算は kurage 側だけ）。
ここで直接チケットを買うと代理店の手数料が出ないので、**紹介元のあるお客様は kurage 側の注文ページ（保守 10時間チケット）へ送る**。

- 決まりは `scripts/helpdesk_order_hook.php`（`helpdesk_deploy.py` が config.php の末尾に写す）。確認は `php scripts/check_helpdesk_hook.php`。
- 紹介元の見つけ方: kurage 側のお客様台帳のメールアドレス → この店の注文のメールアドレス → ブラウザが覚えている紹介元（30日）。取扱中の代理店だけ。
- kurage 側で入金済みになると、`vibe_helpdesk.php` が `/helpdesk/` へ時間を足す（お客様のメールアドレスで突き合わせる）。
- kurage 側の注文ページは 𝕏 のログインが要る。



当面は `KAPP_ADMIN`（`xb_bittensor`）のみが販売します。将来のマーケットプレイス化に
備えて登録の受け口は開けてあり、**承認フラグ**で出品を止めています。管理者は
`sellers.php?admin=1` から承認できます。

## 価格

出品時に**税別価格**を入れると、消費税10%（切り捨て）を足した税込で表示・請求します。
`0` 円は無料配布で、注文と同時にダウンロードが開きます（決済を挟みません）。

## 先行応援価格（価格ごとの販売本数）

画面の表示は「先行応援価格・残り◯本」（2026-12-15 に「限定価格」から変更。X-Direct Kurage Mind と同じ言い方にそろえた）。

2026-12-12 から、商品は**いまの税別価格で1本まで**注文を受けます（売れたら価格を上げていく）。

- 数えるのは**注文が入った時点**（銀行振込の入金を待たない）。いたずら判定と取り消した注文は数えない
- 上限に達すると、商品ページ・一覧は「この価格での販売は終了しました」「次の価格を問い合わせる」になり、注文ページも受付を止める。上限の判定は台帳の鍵を持ったまま行うので、同時に注文されても超えない
- **価格を上げると**、新しい価格でまた1本売れる（注文の `amount` と商品の `price` が同じものだけを数える）
- 入金されない注文は `admin.php` の「取り消す（枠を戻す）」で `cancelled` にすると枠が戻る。入金済みは取り消せない
- 商品ごとに本数を変えるときは台帳 `apps.json` の `price_limit`。既定は `KAPP_PRICE_LIMIT`（1）
- 無料・開発中・配布ファイルを持たない（公式サイトで配布する）掲載は対象外

## 開発

```bash
php scripts/check_kappstore.php   # 台帳・認可・請求書PDFの確認（44項目）
php scripts/check_mcp.php         # 取次店の MCP の確認（65項目）
python3 scripts/make_ogp.py       # OGP画像を作り直す
bash scripts/deploy.sh            # heteml へ公開
```

`scripts/deploy.sh` は `aixec/.env` の FTP 認証情報を使います。実行時設定
`public/kapp_config.php` はリポジトリに入れません（`kapp_config.php.example` を参照）。

### heteml の注意点

- **PHPのバージョンは `.htaccess` で決まります。** `AddHandler php8.3-script .php` を
  置かないと **5.6 で動きます**（新規サブドメインの既定）。`public/.htaccess` を
  消さないでください。
- `auth_common.php` は同じディレクトリの `config.php` を require します。
  kurage 側の `config.php` には kfreqai / rqdb4ai の API 認証情報が入っているので
  **流用せず**、`public/config.php`（空）を置いています。使わない認証情報を、
  置く理由のないドキュメントルートに増やさないためです。

## ライセンス

MIT License. 出品されるアプリ個別のライセンスは、各アプリの同梱物によります。

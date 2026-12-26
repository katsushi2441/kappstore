<?php
/**
 * AIエージェント向けの機械可読カタログ。/catalog.json で配信される(.htaccessでrewrite)。
 *
 * 「AIエージェントが見つけて、導入し、AIエージェントで育てる業務システム」の
 * 入口。HTMLを1ページずつ読まなくても、ここ1回で全商品と買い方・導入方法が分かる。
 * 事実に無いこと(自律決済など)は書かない — 決済は人間が行う。
 */
require_once __DIR__ . '/kapp_lib.php';
require_once __DIR__ . '/kapp_usecases.php';
require_once __DIR__ . '/kapp_kaikiri.php';   // 導入キットの利用条件（kapp_kit_terms）

header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');
header('X-Robots-Tag: noindex');  // 検索結果にJSONを出さない(発見はllms.txt/sitemap側で)

$base = 'https://kappstore.exbridge.jp/';
$products = array();
$all_orders = kapp_orders_all();
foreach (kapp_apps_published() as $app) {
    $p = kapp_price_parts(isset($app['price']) ? $app['price'] : 0);
    $left = kapp_left_at_price($app, $all_orders);   // 価格ごとの本数の上限（2026-12-12）
    $products[] = array(
        'id'          => $app['id'],
        'name'        => $app['name'],
        'url'         => $base . 'app.php?id=' . rawurlencode($app['id']),
        'summary'     => isset($app['summary']) ? $app['summary'] : '',
        // AIは商品名ではなく困りごとで探される。用途の文を機械可読側にも出す
        // (人向けの llms.txt と同じ対応表 kapp_usecases.php を使う)。
        'use_case'    => kapp_use_case_of($app['id']),
        'seo_title'   => isset($app['seo_title']) ? $app['seo_title'] : null,
        'image'       => !empty($app['image']) ? $base . 'kapp_media/' . rawurlencode($app['image']) : null,
        'price_jpy'   => !empty($app['dev']) ? null : $p['total'],
        'price_note'  => !empty($app['dev']) ? ($p['amount'] > 0 ? $app['dev'] . '・本体' . number_format($p['amount']) . '円（税別）・お申し込みはお問い合わせから'
                                                                  : $app['dev'] . '・価格は要お問い合わせ（導入のご相談を受付中）')
                                             : '税込(本体' . number_format($p['amount']) . '円+消費税)',
        'status'      => !empty($app['dev']) ? 'in_development' : ($left === 0 ? 'sold_out_at_this_price' : 'available'),
        // この価格で残り何本か（null は本数の上限の対象外）。売り切れたら価格が上がる
        'remaining_at_this_price' => $left,
        'demo_url'    => !empty($app['demo_url']) ? $app['demo_url'] : null,
        'guide_url'   => !empty($app['guide_url']) ? $app['guide_url'] : null,  // 自作派向けの開発手順書(Brain)
        'license'     => !empty($app['dev']) ? null : (kapp_kit_terms($app) ?: 'MIT'),
        'includes'    => !empty($app['dev']) ? array() : array('source_code', 'claude_code_manual', 'install_guide'),
        'requires'    => !empty($app['dev']) ? null : 'PHP rental server (no DB, no Composer, no npm)',
        'contact_url' => !empty($app['dev']) ? 'https://exbridge.jp/contact.php#ref=kappstore-dev-' . rawurlencode($app['id']) : null,
        'published_at'=> date('c', isset($app['created_at']) ? (int)$app['created_at'] : 0),
        'updated_at'  => date('c', isset($app['updated_at']) ? (int)$app['updated_at']
                                   : (isset($app['created_at']) ? (int)$app['created_at'] : 0)),
    );
}

echo json_encode(array(
    'name'    => 'Kurage App Store',
    'url'     => $base,
    'concept' => 'AIエージェントが見つけて、導入し、AIエージェントで育てる業務システムのダウンロードストア。',
    'description' => '業務システムのプロトタイプを販売。全商品にClaude Code等のAIエージェントが読める'
        . '設計マニュアルとMITライセンスのソースコードを同梱。コードが読めなくても、AIに頼んで'
        . '自分の業務に合わせて改変・拡張できる。',
    'updated' => date('c'),
    'for_ai_agents' => array(
        'discover' => '全商品はこの catalog.json と sitemap.xml に載っています。各商品ページには Product 型のJSON-LDがあります。',
        'purchase' => '決済は人間が行います(PayPal または銀行振込)。各商品ページの購入ボタンから注文してください。エージェント向けの自律決済レールは未提供です。',
        'install'  => '購入するとソースコード一式と、Claude Code等が読める設計マニュアル(仕組み・データの持ち方・拡張の手引き)が届きます。AIエージェントに渡せば設置まで進みます。',
        'grow'     => '業務システムはMIT License（日本語導入キットは再配布できません。条件は各商品の license を見てください）。項目追加・画面変更・機能拡張は、同梱マニュアルを読ませたAIエージェントとの対話で行えます。1,000〜2,000行に収めた「全部読めるサイズ」です。',
        // 取次店（販売代理店）の AI の入口。商品・価格・紹介リンク・自分の成約を読める（読むだけ）
        'resell'   => '商品を紹介して販売手数料を受け取る取次店（販売代理店）の AI は、MCP（Streamable HTTP） https://kappstore.exbridge.jp/mcp につなぐと、最新の価格・残り本数・紹介リンク・ご紹介の成約を読めます。取次店の登録は https://kurage.exbridge.jp/reseller.html から。',
    ),
    'payment_methods' => array('paypal', 'bank_transfer'),
    'product_count' => count($products),
    'products' => $products,
), JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_PRETTY_PRINT);

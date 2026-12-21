<?php
// 取次店の MCP（public/mcp.php・kapp_mcp.php）の動作確認。本番の台帳には触らない。
// 実行: php scripts/check_mcp.php
//
// 一時フォルダに台帳（商品・注文・代理店）を作り、PHP の内蔵サーバーで mcp.php を
// 本当に HTTP で叩く（鍵の渡し方・401・405・通知の 202 まで見るため）。

$tmp = sys_get_temp_dir() . '/kappstore-mcp-check-' . getmypid();
@mkdir($tmp . '/data', 0700, true);
@mkdir($tmp . '/web', 0700, true);
$secret = str_repeat('s', 40);

define('KAPP_DATA_DIR', $tmp . '/data');
define('KAPP_AGENTS_JSON', $tmp . '/agents.json');
define('KAPP_MCP_SECRET', $secret);
// 受託制作: プランの定義は kurage 側の実物を読む（写しを持たない）。注文と支払いは一時の台帳
define('KAPP_VIBE_PLANS', realpath(__DIR__ . '/../../kurage_web/vibe_plans.php'));
define('KAPP_VIBE_ORDERS', $tmp . '/vibe_orders.json');
define('KAPP_VIBE_PAYOUTS', $tmp . '/vibe_payouts.json');
require_once __DIR__ . '/../public/kapp_mcp.php';

$failures = 0;
function check($label, $actual, $expected) {
    global $failures;
    $ok = $actual === $expected;
    if (!$ok) { $failures++; }
    printf("%s %s%s\n", $ok ? 'ok  ' : 'NG  ', $label,
        $ok ? '' : ' (期待 ' . var_export($expected, true) . ' / 実際 ' . var_export($actual, true) . ')');
}

/* ---- 台帳を用意する ---- */
file_put_contents(KAPP_AGENTS_JSON, json_encode(array('agents' => array(
    array('x' => 'Toritsugi_A', 'status' => 'active',  'email' => 'a@example.test', 'type' => 'dairiten', 'rate' => 0.30),
    array('x' => 'toritsugi_b', 'status' => 'active',  'email' => 'b@example.test', 'type' => 'tokuyaku', 'rate' => 0.50, 'brand' => 'uchinai'),
    array('x' => 'machi_c',     'status' => 'applied', 'email' => 'c@example.test'),
))));
$now = time();
$apps = array(
    array('id' => 'aaaaaaaaaaaaaaa1', 'name' => '予約システムをオンプレミスで（Kurage 予約 kreserve）', 'seller' => 'xb_bittensor',
          'summary' => 'サロン向けの予約ページ', 'body' => "本文です\n4ステップで予約", 'price' => 100000, 'file' => 'a.zip',
          'status' => 'published', 'created_at' => $now - 300, 'demo_url' => 'https://proto.exbridge.jp/kreserve/', 'image' => 'a.png'),
    array('id' => 'aaaaaaaaaaaaaaa2', 'name' => 'Kurage LINE CRM', 'seller' => 'xb_bittensor', 'summary' => 'LINEの相談を記録',
          'price' => 50000, 'file' => 'b.zip', 'status' => 'published', 'created_at' => $now - 200),
    array('id' => 'aaaaaaaaaaaaaaa3', 'name' => '無料の見本', 'seller' => 'xb_bittensor', 'summary' => '無料', 'price' => 0, 'file' => 'c.zip',
          'status' => 'published', 'created_at' => $now - 100),
    array('id' => 'aaaaaaaaaaaaaaa4', 'name' => '開発中の品', 'seller' => 'xb_bittensor', 'summary' => '開発中', 'price' => 80000, 'dev' => '開発中',
          'status' => 'published', 'created_at' => $now - 90),
    array('id' => 'aaaaaaaaaaaaaaa5', 'name' => '下書きの品', 'seller' => 'xb_bittensor', 'summary' => '非公開', 'price' => 80000, 'file' => 'e.zip',
          'status' => 'draft', 'created_at' => $now - 80),
);
file_put_contents(KAPP_APPS, json_encode(array('apps' => $apps)));
$order = function ($id, $app, $amount, $agent, $status, $extra = array()) use ($now) {
    return array_merge(array('id' => $id, 'invoice_no' => 'KAS-TEST-' . $id, 'user' => 'okyaku', 'token' => 'tok' . $id,
        'app_id' => $app, 'app_name' => 'APP ' . $app, 'seller' => 'xb_bittensor', 'billing_name' => '秘密のお客様株式会社',
        'contact' => '秘密 太郎', 'email' => 'himitsu@example.test', 'method' => 'bank', 'amount' => $amount,
        'tax' => (int)floor($amount * 0.1), 'total' => $amount + (int)floor($amount * 0.1),
        'agent' => $agent, 'agent_rate' => $agent !== '' ? 0.10 : 0.0, 'agent_ref' => $agent,
        'status' => $status, 'created_at' => $now - 50), $extra);
};
file_put_contents(KAPP_ORDERS, json_encode(array('seq' => 5, 'orders' => array(
    $order('o1', 'aaaaaaaaaaaaaaa2', 50000, 'toritsugi_a', 'paid', array('paid_at' => $now - 10)),   // A の成約（LINE CRM はこれで売り切れ）
    $order('o2', 'aaaaaaaaaaaaaaa1', 90000, 'toritsugi_a', 'unpaid'),                                  // A の入金待ち（前の価格）
    $order('o3', 'aaaaaaaaaaaaaaa1', 90000, 'toritsugi_a', 'cancelled'),                               // A の取消
    $order('o4', 'aaaaaaaaaaaaaaa1', 90000, 'toritsugi_b', 'paid', array('paid_at' => $now - 5)),      // B の成約（A に見せない）
    $order('o5', 'aaaaaaaaaaaaaaa1', 90000, 'toritsugi_a', 'unpaid', array('spam' => 'ボット')),       // いたずら
    $order('o6', 'aaaaaaaaaaaaaaa1', 90000, '', 'paid'),                                               // 紹介なし
))));

$vorder = function ($id, $brand, $plan, $amount, $agent, $status, $extra = array()) use ($now) {
    return array_merge(array('id' => $id, 'invoice_no' => 'VP-TEST-' . $id, 'user' => 'okyaku', 'billing_name' => '秘密のお客様株式会社',
        'contact' => '秘密 太郎', 'email' => 'himitsu@example.test', 'brand' => $brand, 'brand_name' => 'BRAND ' . $brand,
        'plan' => $plan, 'plan_label' => 'PLAN ' . $plan, 'qty' => 1, 'amount' => $amount, 'tax' => (int)floor($amount * 0.1),
        'total' => $amount + (int)floor($amount * 0.1), 'agent' => $agent, 'agent_rate' => 0.30, 'status' => $status,
        'created_at' => $now - 20), $extra);
};
file_put_contents(KAPP_VIBE_ORDERS, json_encode(array('seq' => 3, 'orders' => array(
    $vorder('v1', 'kurage', 'standard_with_support', 300000, 'toritsugi_a', 'paid', array('paid_at' => $now - 8)),   // A の受託制作・支払い済み
    $vorder('v2', 'oss', 'oss_standard', 100000, 'toritsugi_a', 'unpaid'),                                          // A の入金待ち
    $vorder('v3', 'kurage', 'standard_with_support', 300000, 'toritsugi_b', 'paid'),                                // B の成約
))));
file_put_contents(KAPP_VIBE_PAYOUTS, json_encode(array('payouts' => array(
    array('agent' => 'toritsugi_a', 'order_ids' => array('v1'), 'at' => $now - 3),
))));

/* ---- 鍵 ---- */
$keyA = kapp_mcp_key_for('@Toritsugi_A');
check('鍵は 𝕏 のID.40桁', (bool)preg_match('/^toritsugi_a\.[0-9a-f]{40}$/', $keyA), true);
check('鍵から取次店が引ける', kapp_mcp_agent_from_key($keyA), 'toritsugi_a');
check('審査待ちには鍵を出さない', kapp_mcp_key_for('machi_c'), '');
check('登録の無い人には鍵を出さない', kapp_mcp_key_for('dareka'), '');
check('他人のIDに付け替えた鍵は通らない', kapp_mcp_agent_from_key('toritsugi_b.' . substr($keyA, strlen('toritsugi_a.'))), '');
check('形の違う鍵は通らない', kapp_mcp_agent_from_key('toritsugi_a'), '');

/* ---- 本当に HTTP で叩く ---- */
$pub = realpath(__DIR__ . '/../public');
foreach (array('mcp.php', 'kapp_mcp.php', 'kapp_lib.php', 'kapp_usecases.php', 'kapp_categories.php') as $f) { copy($pub . '/' . $f, $tmp . '/web/' . $f); }
file_put_contents($tmp . '/web/kapp_config.php', "<?php\ndefine('KAPP_DATA_DIR', " . var_export(KAPP_DATA_DIR, true) . ");\n"
    . "define('KAPP_AGENTS_JSON', " . var_export(KAPP_AGENTS_JSON, true) . ");\ndefine('KAPP_MCP_SECRET', " . var_export($secret, true) . ");\n"
    . "define('KAPP_VIBE_PLANS', " . var_export(KAPP_VIBE_PLANS, true) . ");\ndefine('KAPP_VIBE_ORDERS', " . var_export(KAPP_VIBE_ORDERS, true) . ");\n"
    . "define('KAPP_VIBE_PAYOUTS', " . var_export(KAPP_VIBE_PAYOUTS, true) . ");\n");
// mcp.php は kapp_lib.php を先に読むので、台帳の場所は auto_prepend で先に決める
file_put_contents($tmp . '/web/pre.php', "<?php require __DIR__ . '/kapp_config.php';\n");
$port = 0;
for ($p = 18300; $p < 18500; $p++) { $s = @stream_socket_server('tcp://127.0.0.1:' . $p); if ($s) { fclose($s); $port = $p; break; } }
if (!$port) { echo "NG   空きポートが無い\n"; exit(1); }
$proc = proc_open(array(PHP_BINARY, '-d', 'auto_prepend_file=' . $tmp . '/web/pre.php', '-S', '127.0.0.1:' . $port, '-t', $tmp . '/web'),
    array(array('pipe', 'r'), array('file', '/dev/null', 'w'), array('file', $tmp . '/server.log', 'w')), $pipes);
usleep(600000);

function http($port, $method, $path, $body = null, $headers = array()) {
    $ch = curl_init('http://127.0.0.1:' . $port . $path);
    $h = array_merge(array('Content-Type: application/json', 'Accept: application/json, text/event-stream'), $headers);
    curl_setopt_array($ch, array(CURLOPT_CUSTOMREQUEST => $method, CURLOPT_RETURNTRANSFER => true, CURLOPT_HTTPHEADER => $h, CURLOPT_TIMEOUT => 10));
    if ($body !== null) { curl_setopt($ch, CURLOPT_POSTFIELDS, is_string($body) ? $body : json_encode($body)); }
    $res = curl_exec($ch); $code = curl_getinfo($ch, CURLINFO_HTTP_CODE); curl_close($ch);
    return array($code, $res, json_decode((string)$res, true));
}
function call($port, $tool, $args, $headers = array(), $path = '/mcp.php') {
    $r = http($port, 'POST', $path, array('jsonrpc' => '2.0', 'id' => 7, 'method' => 'tools/call',
        'params' => array('name' => $tool, 'arguments' => $args ? $args : new stdClass())), $headers);
    $j = $r[2];
    $text = isset($j['result']['content'][0]['text']) ? $j['result']['content'][0]['text'] : '';
    return array($r[0], !empty($j['result']['isError']), json_decode($text, true), $text);
}
$A = array('Authorization: Bearer ' . $keyA);

$r = http($port, 'POST', '/mcp.php', array('jsonrpc' => '2.0', 'id' => 1, 'method' => 'initialize',
    'params' => array('protocolVersion' => '2025-06-18', 'capabilities' => new stdClass(), 'clientInfo' => array('name' => 't', 'version' => '0'))));
check('initialize 200', $r[0], 200);
check('initialize サーバー名', $r[2]['result']['serverInfo']['name'], 'kappstore');
check('initialize 版をそのまま返す', $r[2]['result']['protocolVersion'], '2025-06-18');
$r = http($port, 'POST', '/mcp.php', array('jsonrpc' => '2.0', 'method' => 'notifications/initialized'));
check('通知は 202・本文なし', array($r[0], $r[1]), array(202, ''));
$r = http($port, 'POST', '/mcp.php', array('jsonrpc' => '2.0', 'id' => 2, 'method' => 'tools/list'));
$names = array(); foreach ($r[2]['result']['tools'] as $t) { $names[] = $t['name']; }
check('道具は6つ', $names, array('kapp_program', 'kapp_products', 'kapp_product', 'kapp_services', 'kapp_referral_link', 'kapp_my_sales'));
$r = http($port, 'GET', '/mcp.php', null, array('Accept: text/event-stream'));
check('SSE の GET は 405', $r[0], 405);
$r = http($port, 'POST', '/mcp.php', '{こわれた');
check('こわれた JSON は 400', $r[0], 400);
$r = http($port, 'POST', '/mcp.php', array('jsonrpc' => '2.0', 'id' => 3, 'method' => 'nai/method'));
check('無い method は -32601', $r[2]['error']['code'], -32601);
$r = http($port, 'POST', '/mcp.php', array('jsonrpc' => '2.0', 'id' => 3, 'method' => 'tools/list'), array('Authorization: Bearer toritsugi_a.' . str_repeat('0', 40)));
check('合わない鍵は 401', $r[0], 401);
$r = http($port, 'POST', '/mcp.php', array(array('jsonrpc' => '2.0', 'id' => 1, 'method' => 'ping'), array('jsonrpc' => '2.0', 'id' => 2, 'method' => 'ping')));
check('まとめて送ると配列で返る', count($r[2]), 2);

/* 条件 */
$r = call($port, 'kapp_program', array());
check('条件: 率は台帳の決まりと同じ', $r[2]['commission']['rate'], (float)KAPP_AGENT_RATE);
check('条件: 特商法の URL', $r[2]['legal']['tokusho_url'], 'https://kurage.exbridge.jp/tokusho.php');
check('条件: 鍵なしは connected_as が null', $r[2]['connected_as'], null);

/* 商品（鍵なし） */
$r = call($port, 'kapp_products', array());
$by = array(); foreach ($r[2]['products'] as $p) { $by[$p['id']] = $p; }
check('商品: 公開中だけ（下書きは出ない）', array_keys($by), array('aaaaaaaaaaaaaaa4', 'aaaaaaaaaaaaaaa3', 'aaaaaaaaaaaaaaa2', 'aaaaaaaaaaaaaaa1'));
check('商品: 税別と税込', array($by['aaaaaaaaaaaaaaa1']['price_excl_tax_jpy'], $by['aaaaaaaaaaaaaaa1']['price_incl_tax_jpy']), array(100000, 110000));
check('商品: 前の価格の注文は今の残りに数えない', $by['aaaaaaaaaaaaaaa1']['remaining_at_this_price'], 1);
check('商品: 売れた価格は残り0・買い方は次の価格待ち', array($by['aaaaaaaaaaaaaaa2']['remaining_at_this_price'], $by['aaaaaaaaaaaaaaa2']['how_to_buy']), array(0, 'sold_out_at_this_price'));
check('商品: 手数料は本体の10%', $by['aaaaaaaaaaaaaaa1']['commission_jpy_excl_tax'], 10000);
check('商品: 無料は手数料の対象外', array($by['aaaaaaaaaaaaaaa3']['how_to_buy'], $by['aaaaaaaaaaaaaaa3']['commission_jpy_excl_tax']), array('free_download', null));
check('商品: 開発中は価格を出さない', array($by['aaaaaaaaaaaaaaa4']['status'], $by['aaaaaaaaaaaaaaa4']['price_incl_tax_jpy']), array('in_development', null));
check('商品: 鍵なしは紹介リンクを返さない', isset($by['aaaaaaaaaaaaaaa1']['referral_page_url']), false);
$r = call($port, 'kapp_products', array('q' => '予約　サロン'));
check('商品: 語で探す（全角の空白で区切る）', $r[2]['total'], 1);
$r = call($port, 'kapp_products', array('ids' => array('aaaaaaaaaaaaaaa2', 'aaaaaaaaaaaaaaa5')));
check('商品: ID で絞る（下書きは出ない）', $r[2]['total'], 1);
$r = call($port, 'kapp_products', array('category' => 'nai-bunya'));
check('商品: 無い分野はエラー', $r[1], true);

/* 商品（鍵あり） */
$r = call($port, 'kapp_products', array(), $A);
$by = array(); foreach ($r[2]['products'] as $p) { $by[$p['id']] = $p; }
check('鍵あり: 紹介リンク（説明ページ）', $by['aaaaaaaaaaaaaaa1']['referral_page_url'], 'https://kappstore.exbridge.jp/app.php?id=aaaaaaaaaaaaaaa1&agent=toritsugi_a');
check('鍵あり: 紹介リンク（注文ページ）', $by['aaaaaaaaaaaaaaa1']['referral_order_url'], 'https://kappstore.exbridge.jp/order.php?id=aaaaaaaaaaaaaaa1&agent=toritsugi_a');
check('鍵あり: 売り切れの価格は注文リンクなし', $by['aaaaaaaaaaaaaaa2']['referral_order_url'], null);
$r = call($port, 'kapp_products', array(), array('X-Kapp-Key: ' . $keyA));
check('鍵は X-Kapp-Key でも通る', $r[2]['connected_as'], 'toritsugi_a');
$r = call($port, 'kapp_products', array(), array(), '/mcp.php?key=' . $keyA);
check('鍵は ?key= でも通る', $r[2]['connected_as'], 'toritsugi_a');

$r = call($port, 'kapp_product', array('id' => 'https://kappstore.exbridge.jp/app.php?id=aaaaaaaaaaaaaaa1'), $A);
check('1件: URL でも引ける・本文つき', $r[2]['body'], "本文です\n4ステップで予約");
check('1件: 売り主は当社', strpos($r[2]['legal']['seller_of_record'], '株式会社エクスブリッジ') === 0, true);
$r = call($port, 'kapp_product', array('id' => 'aaaaaaaaaaaaaaa5'), $A);
check('1件: 下書きは見つからない', $r[1], true);

/* 紹介リンク */
$r = call($port, 'kapp_referral_link', array());
check('紹介リンク: 鍵なしはエラー', $r[1], true);
$r = call($port, 'kapp_referral_link', array(), $A);
check('紹介リンク: 省くと店のトップ', $r[2]['referral_url'], 'https://kappstore.exbridge.jp/?agent=toritsugi_a');
$r = call($port, 'kapp_referral_link', array('url' => 'https://kappstore.exbridge.jp/c-bousai?agent=toritsugi_b#top'), $A);
check('紹介リンク: 他人の紹介元は付け替える', $r[2]['referral_url'], 'https://kappstore.exbridge.jp/c-bousai?agent=toritsugi_a#top');
$r = call($port, 'kapp_referral_link', array('url' => 'https://example.com/'), $A);
check('紹介リンク: よそのサイトはエラー', $r[1], true);
$r = call($port, 'kapp_referral_link', array('url' => 'https://evilexbridge.jp/'), $A);
check('紹介リンク: 名前の似たよそのサイトはエラー', $r[1], true);
$r = call($port, 'kapp_referral_link', array('url' => 'https://exbridge.jp/contact.php'), $A);
check('紹介リンク: ご相談フォームは agent= を付ける', $r[2]['referral_url'], 'https://exbridge.jp/contact.php?agent=toritsugi_a');
$r = call($port, 'kapp_referral_link', array('url' => 'https://kurage.exbridge.jp/vibe-oss.html'), $A);
check('紹介リンク: ほかの当社ページは入口を通す', $r[2]['referral_url'],
    'https://kurage.exbridge.jp/vibe-ref.php?agent=toritsugi_a&to=' . rawurlencode('https://kurage.exbridge.jp/vibe-oss.html'));

/* 受託制作 */
$brands = kapp_mcp_vibe_brands();
$r = call($port, 'kapp_services', array());
$sv = array(); foreach ($r[2]['services'] as $x) { $sv[$x['brand'] . '/' . $x['plan']] = $x; }
check('受託: 鍵なしでもプランと価格は読める（kurage 側の定義と同じ額）', $sv['kurage/standard_with_support']['price_excl_tax_jpy'],
    (int)$brands['kurage']['plans']['standard_with_support']['amount']);
check('受託: 税込', $sv['kurage/standard_with_support']['price_incl_tax_jpy'], (int)floor($brands['kurage']['plans']['standard_with_support']['amount'] * 1.1));
check('受託: 鍵なしは率もリンクも返さない', array(isset($sv['kurage/standard_with_support']['commission_rate']), isset($sv['kurage/standard_with_support']['referral_order_url'])), array(false, false));
check('受託: 専用ブランドはほかの人に見せない', isset($sv['uchinai/standalone']), false);
$r = call($port, 'kapp_services', array(), $A);
$sv = array(); foreach ($r[2]['services'] as $x) { $sv[$x['brand'] . '/' . $x['plan']] = $x; }
check('受託: 取次店の率（30%）と手数料', array($sv['kurage/standard_with_support']['commission_rate'], $sv['kurage/standard_with_support']['commission_jpy_excl_tax']),
    array(0.30, (int)floor($brands['kurage']['plans']['standard_with_support']['amount'] * 0.30)));
check('受託: 注文ページの紹介リンク', $sv['oss/oss_standard']['referral_order_url'], 'https://kurage.exbridge.jp/vibe-prototype.php?brand=oss&plan=oss_standard&agent=toritsugi_a');
check('受託: 2日シリーズとご相談フォームの紹介リンク', array($r[2]['other'][0]['referral_page_url'], $r[2]['other'][1]['referral_page_url']),
    array('https://kappstore.exbridge.jp/ai-2days?agent=toritsugi_a', 'https://exbridge.jp/contact.php?agent=toritsugi_a'));
$keyB = kapp_mcp_key_for('toritsugi_b');
$r = call($port, 'kapp_services', array(), array('X-Kapp-Key: ' . $keyB));
$sv = array(); foreach ($r[2]['services'] as $x) { $sv[$x['brand'] . '/' . $x['plan']] = $x; }
check('受託: 特約店は制作50%・保守0%（プランの上書き）', array((float)$sv['kurage/standard_with_support']['commission_rate'], (float)$sv['kurage/maintenance']['commission_rate']), array(0.50, 0.0));
check('受託: 特約店には自分の専用ブランドが出る', isset($sv['uchinai/standalone']), true);

/* 成約 */
$r = call($port, 'kapp_my_sales', array());
check('成約: 鍵なしはエラー', $r[1], true);
$r = call($port, 'kapp_my_sales', array(), $A);
$nos = array(); foreach ($r[2]['orders'] as $o) { $nos[] = $o['order_no'] . ':' . $o['status']; }
sort($nos);
check('成約: 自分の紹介だけ・App Store と受託制作の両方（他人・紹介なし・いたずらは出ない）', $nos,
    array('KAS-TEST-o1:paid', 'KAS-TEST-o2:unpaid', 'KAS-TEST-o3:cancelled', 'VP-TEST-v1:paid', 'VP-TEST-v2:unpaid'));
check('成約: 新しい順', $r[2]['orders'][0]['order_no'], 'VP-TEST-v1');
check('成約: 確定は入金済みだけ（5,000＋90,000）', array($r[2]['summary']['confirmed'], $r[2]['summary']['confirmed_fee_excl_tax_jpy'], $r[2]['summary']['confirmed_fee_incl_tax_jpy']), array(2, 95000, 104500));
check('成約: 入金待ち（9,000＋30,000）', array($r[2]['summary']['waiting_payment'], $r[2]['summary']['waiting_fee_excl_tax_jpy']), array(2, 39000));
check('成約: お振込み済みと、これから', array($r[2]['summary']['paid_out'], $r[2]['summary']['paid_out_fee_incl_tax_jpy'], $r[2]['summary']['not_yet_paid_out_fee_incl_tax_jpy']), array(1, 99000, 5500));
check('成約: 受託制作は source=service', $r[2]['orders'][0]['source'], 'service');
$leak = false;
foreach (array('秘密', 'himitsu', 'okyaku', 'toko1', 'tok') as $w) { if (strpos($r[3], $w) !== false) { $leak = true; } }
check('成約: お客様の名前・連絡先・注文の鍵が出ない', $leak, false);
$r = call($port, 'kapp_my_sales', array('since' => '2099-01-01'), $A);
check('成約: since で絞る', $r[2]['summary']['orders'], 0);
$r = call($port, 'kapp_my_sales', array('since' => 'kinou'), $A);
check('成約: 日付の形が違えばエラー', $r[1], true);

/* 取扱中でなくなった取次店の鍵は通らない */
$d = json_decode(file_get_contents(KAPP_AGENTS_JSON), true); $d['agents'][0]['status'] = 'suspended';
file_put_contents(KAPP_AGENTS_JSON, json_encode($d));
$r = http($port, 'POST', '/mcp.php', array('jsonrpc' => '2.0', 'id' => 9, 'method' => 'tools/list'), $A);
check('停止した取次店の鍵は 401', $r[0], 401);

proc_terminate($proc); proc_close($proc);
exec('rm -rf ' . escapeshellarg($tmp));
echo $failures === 0 ? "\nすべて ok\n" : "\nNG が {$failures} 件\n";
exit($failures === 0 ? 0 : 1);

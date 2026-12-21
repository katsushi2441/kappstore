<?php
// 保守サービスへ足す決まり（scripts/helpdesk_order_hook.php）の確認。本番の台帳には触らない。
// 実行: php scripts/check_helpdesk_hook.php
$tmp = sys_get_temp_dir() . '/kappstore-hook-check-' . getmypid();
@mkdir($tmp . '/vibe', 0700, true);
define('KHELP_HOOK_VIBE_DATA', $tmp . '/vibe');
define('KHELP_HOOK_KAPP_ORDERS', $tmp . '/orders.json');
require __DIR__ . '/helpdesk_order_hook.php';
$failures = 0;
function check($label, $actual, $expected) {
    global $failures; $ok = $actual === $expected; if (!$ok) { $failures++; }
    printf("%s %s%s\n", $ok ? 'ok  ' : 'NG  ', $label, $ok ? '' : ' (期待 ' . var_export($expected, true) . ' / 実際 ' . var_export($actual, true) . ')');
}
$U = 'https://kurage.exbridge.jp/vibe-prototype.php?brand=%s&plan=maintenance&agent=%s';

check('台帳が無ければ、ここで売る', khelp_hook_order_url('a@example.test'), '');
file_put_contents($tmp . '/vibe/agents.json', json_encode(['agents' => [
    ['x' => 'Hanbai_A', 'status' => 'active', 'type' => 'dairiten'],
    ['x' => 'tokuyaku_b', 'status' => 'active', 'type' => 'tokuyaku', 'brand' => 'uchinai'],
    ['x' => 'yameta_c', 'status' => 'suspended'],
]]));
file_put_contents($tmp . '/vibe/customers.json', json_encode(['customers' => [
    ['x' => 'okyaku1', 'email' => 'One@Example.test', 'agent' => 'hanbai_a'],
    ['x' => 'okyaku2', 'email' => 'two@example.test', 'agent' => 'tokuyaku_b'],
    ['x' => 'okyaku3', 'email' => 'three@example.test', 'agent' => 'yameta_c'],
    ['x' => 'okyaku4', 'email' => 'four@example.test', 'agent' => ''],
]]));
file_put_contents($tmp . '/orders.json', json_encode(['orders' => [
    ['email' => 'five@example.test', 'agent' => 'hanbai_a', 'status' => 'paid'],
    ['email' => 'six@example.test', 'agent' => 'hanbai_a', 'status' => 'cancelled'],
    ['email' => 'seven@example.test', 'agent' => 'hanbai_a', 'status' => 'unpaid', 'spam' => 'ボット'],
    ['email' => 'eight@example.test', 'agent' => '', 'status' => 'paid'],
]]));
check('kurage 側のお客様に付いた代理店（メールは大文字小文字を区別しない）', khelp_hook_order_url('one@example.test'), sprintf($U, 'kurage', 'hanbai_a'));
check('専用の入口を持つ代理店のお客様は、その入口へ', khelp_hook_order_url('two@example.test'), sprintf($U, 'uchinai', 'tokuyaku_b'));
check('取扱中でない代理店のお客様は、ここで売る', khelp_hook_order_url('three@example.test'), '');
check('紹介元の無いお客様は、ここで売る', khelp_hook_order_url('four@example.test'), '');
check('この店の注文に付いた代理店', khelp_hook_order_url('five@example.test'), sprintf($U, 'kurage', 'hanbai_a'));
check('取り消した注文は見ない', khelp_hook_order_url('six@example.test'), '');
check('いたずらと判定した注文は見ない', khelp_hook_order_url('seven@example.test'), '');
check('紹介の無い注文のお客様は、ここで売る', khelp_hook_order_url('eight@example.test'), '');
check('知らないお客様は、ここで売る', khelp_hook_order_url('dare@example.test'), '');
$_COOKIE['kurage_agent_ref'] = 'hanbai_a';
check('紹介リンクを踏んだ訪問者（まだ誰か分からない）', khelp_hook_order_url(''), sprintf($U, 'kurage', 'hanbai_a'));
check('登録のあるお客様は、Cookie より登録が先', khelp_hook_order_url('two@example.test'), sprintf($U, 'uchinai', 'tokuyaku_b'));
$_COOKIE['kurage_agent_ref'] = 'yameta_c';
check('取扱中でない代理店の Cookie は見ない', khelp_hook_order_url(''), '');
$_COOKIE['kurage_agent_ref'] = '"><script>';
check('形のおかしな Cookie は見ない', khelp_hook_order_url(''), '');
exec('rm -rf ' . escapeshellarg($tmp));
echo $failures === 0 ? "\nすべて ok\n" : "\nNG が {$failures} 件\n";
exit($failures === 0 ? 0 : 1);

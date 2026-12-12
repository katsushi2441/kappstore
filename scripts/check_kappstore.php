<?php
// kappstore の台帳・認可・請求書PDFの動作確認。決済APIは呼ばない。
// 実行: php scripts/check_kappstore.php

$tmp = sys_get_temp_dir() . '/kappstore-check-' . getmypid();
@mkdir($tmp, 0700, true);
define('KAPP_DATA_DIR', $tmp);
define('KAPP_ADMIN', 'xb_bittensor');
define('KAPP_ADMIN_EMAIL', 'sysadmin@example.test');
define('KAPP_MAIL_FROM', 'noreply@example.test');

require_once __DIR__ . '/../public/kapp_lib.php';
require_once __DIR__ . '/../public/kapp_invoice.php';

$failures = 0;
function check($label, $actual, $expected) {
    global $failures;
    $ok = $actual === $expected;
    if (!$ok) { $failures++; }
    printf("%s %s (期待 %s / 実際 %s)\n", $ok ? 'ok  ' : 'NG  ', $label,
        var_export($expected, true), var_export($actual, true));
}

/* ---- 販売店 ----
 * 遷移そのものは check_sellers.php で見る。ここでは以降のテストが
 * 必要とする「出品できる販売店」を用意しつつ、入口だけ確かめる。 */
check('最初は販売店0件', count(kapp_sellers()), 0);

/** 応募 → 承認 → 詳細登録 まで通して出品可にする。 */
function make_seller($x, $name, $url = '', $email = '') {
    if ($email === '') { $email = $x . '@example.test'; }
    kapp_apply_seller($x, $name, '担当者', '052-000-0000', $email);
    kapp_approve_seller($x, true);
    return kapp_complete_seller($x, array(
        'name' => $name, 'company' => $name, 'contact' => '担当者',
        'tel' => '052-000-0000', 'email' => $email, 'url' => $url,
        'addr' => '', 'bank' => '三井住友銀行 上前津支店 普通 1234567', 'invoice_no' => '', 'agree' => '1',
    ));
}

check('管理者は応募できる',
    kapp_apply_seller('xb_bittensor', '株式会社エクスブリッジ', '担当', '052-000-0000', 'info@exbridge.test')[0], true);
check('管理者は審査を挟まない', kapp_seller_status(kapp_find_seller('xb_bittensor')), 'approved');
check('管理者でも詳細登録前は出品不可', kapp_is_approved_seller('xb_bittensor'), false);
check('管理者が詳細を登録できる',
    make_seller('xb_bittensor', '株式会社エクスブリッジ', 'https://exbridge.jp/', 'info@exbridge.test')[0], true);
check('管理者が出品できる', kapp_is_approved_seller('xb_bittensor'), true);

check('一般は応募できる',
    kapp_apply_seller('someone', 'サムワン商店', '担当', '052-000-0000', 'someone@example.test')[0], true);
check('一般は審査待ち（出品不可）', kapp_is_approved_seller('someone'), false);

check('大文字小文字を同一視', kapp_is_approved_seller('XB_BitTensor'), true);
check('@付きでも同一視', kapp_is_approved_seller('@xb_bittensor'), true);

check('不正なURLは弾く', make_seller('bad', 'ダメ商店', 'javascript:alert(1)')[0], false);

check('承認して詳細を登録すると出品できる', make_seller('someone', 'サムワン商店')[0], true);
check('承認すると出品できる', kapp_is_approved_seller('someone'), true);

/* ---- アプリ ---- */
$app = array(
    'id' => 'app0001', 'seller' => 'xb_bittensor', 'name' => '見積書作成システム',
    'summary' => '見積書をPDFで出すだけの小さなシステム', 'body' => 'PHP 7以上。DB不要。',
    'demo_url' => 'https://demo.example.com/', 'price' => 3000,
    'file' => 'stored.zip', 'filename' => 'mitsumori.zip', 'filesize' => 20480,
    'image' => '', 'status' => 'published', 'created_at' => time(),
    // 注文の流れを何度も試すので、価格ごとの本数の上限（既定1本）はこの商品だけ広げる。上限そのものは末尾で見る
    'price_limit' => 100,
);
kapp_save_app($app);

$free = $app;
$free['id'] = 'app0002'; $free['name'] = '無料サンプル'; $free['price'] = 0;
kapp_save_app($free);

$draft = $app;
$draft['id'] = 'app0003'; $draft['name'] = '下書き'; $draft['status'] = 'draft';
kapp_save_app($draft);

check('公開中は2件（下書きは出ない）', count(kapp_apps_published()), 2);
check('全件では3件', count(kapp_apps_all()), 3);
check('IDで引ける', kapp_find_app('app0001')['name'], '見積書作成システム');
check('販売者で引ける', count(kapp_seller_apps('xb_bittensor')), 3);
check('別の販売者では0件', count(kapp_seller_apps('someone')), 0);

// 同じIDで保存すると増えずに置き換わる（二重登録の防止）
$app['name'] = '見積書作成システム v2';
kapp_save_app($app);
check('同じIDは上書き（増えない）', count(kapp_apps_all()), 3);
check('上書きされている', kapp_find_app('app0001')['name'], '見積書作成システム v2');

/* ---- 価格 ---- */
$p = kapp_price_parts(3000);
check('税額10%', $p['tax'], 300);
check('税込', $p['total'], 3300);
check('0円は0円のまま', kapp_price_parts(0)['total'], 0);
// 端数は切り捨て（請求書と画面でずれないこと）
check('端数は切り捨て', kapp_price_parts(999)['tax'], 99);

/* ---- 注文と購入判定 ---- */
check('最初は注文0件', count(kapp_user_orders('alice')), 0);
check('未購入ならダウンロード不可', kapp_has_paid('alice', 'app0001'), false);

$r = kapp_create_order('alice', kapp_find_app('app0001'), '株式会社アリス', '山田', 'bank');
check('注文できる', $r[0], true);
$order_id = $r[1];
$order = kapp_find_order('alice', $order_id);
check('請求書番号の連番', substr($order['invoice_no'], -4), '0001');
check('税込3,300円', $order['total'], 3300);
check('初期は未入金', $order['status'], 'unpaid');
check('未入金ではまだ落とせない', kapp_has_paid('alice', 'app0001'), false);

kapp_mark_paid('alice', $order_id, 'PAYPAL-XYZ');
check('入金を記録できる', kapp_find_order('alice', $order_id)['status'], 'paid');
check('入金後は落とせる', kapp_has_paid('alice', 'app0001'), true);
check('別アプリは落とせない', kapp_has_paid('alice', 'app0003'), false);

// 無料アプリは注文と同時に購入済みになる
$r = kapp_create_order('alice', kapp_find_app('app0002'), '@alice', '', 'free');
check('無料は即購入済み', kapp_find_order('alice', $r[1])['status'], 'paid');
check('無料は落とせる', kapp_has_paid('alice', 'app0002'), true);

// 他人の購入で自分が落とせてはいけない（ここが破れると売上が消える）
check('bobはaliceの購入で落とせない', kapp_has_paid('bob', 'app0001'), false);
check('bobの注文は0件', count(kapp_user_orders('bob')), 0);
check('bobからaliceの注文は引けない', kapp_find_order('bob', $order_id), null);

// 他人になりすまして入金済みにできない
$r = kapp_mark_paid('bob', $order_id, 'FAKE');
check('他人の注文は入金にできない', $r[0], false);

$r = kapp_create_order('bob', kapp_find_app('app0001'), '株式会社ボブ', '', 'bank');
check('連番が進む', substr(kapp_find_order('bob', $r[1])['invoice_no'], -4), '0003');

/* ---- 請求書PDF ---- */
$pdf = kapp_invoice_pdf(kapp_find_order('alice', $order_id));
check('PDFのヘッダ', substr($pdf, 0, 8), '%PDF-1.4');
check('PDFの終端', substr($pdf, -5), '%%EOF');
check('中身がある', strlen($pdf) > 3000, true);
// ASCIIとCJKは別々に描画されるので、それぞれの断片で確認する
check('品目にアプリ名が入る', strpos($pdf, kapp_pdf_hex('見積書作成システム')) !== false, true);
check('銀行名が入っている', strpos($pdf, kapp_pdf_hex('三井住友銀行')) !== false, true);
check('口座番号が入っている', strpos($pdf, '7312531') !== false, true);
check('税込金額が入っている', strpos($pdf, '3,300') !== false, true);



/* ---- 通知の宛先（ここが空だと注文に気づけない）---- */
check('販売店のメールを保存している', kapp_find_seller('xb_bittensor')['email'], 'info@exbridge.test');
check('販売店の通知先を引ける', kapp_seller_email('xb_bittensor'), 'info@exbridge.test');
// メール未登録の販売店は、管理者へ落とす（通知が消えるのが一番まずい）
// メールは応募時の必須項目なので、未登録が残るのは status を持たない
// 古い形式のレコードだけ。そこでも通知が消えないことを確かめる
kapp_ledger_update(KAPP_SELLERS, 'sellers', function (&$data) {
    $data['sellers'][] = array('x' => 'legacy_nomail', 'name' => '旧レコード', 'approved' => true,
        'created_at' => time(), 'updated_at' => time());
    return array(true, '');
});
check('メール未登録なら管理者へ落ちる', kapp_seller_email('legacy_nomail'), 'sysadmin@example.test');
check('存在しない販売店でも管理者へ落ちる', kapp_seller_email('nobody'), 'sysadmin@example.test');
check('不正な形式のメールは登録できない',
    kapp_apply_seller('baddr', 'ダメ商店', '担当', '052-000-0000', 'not-an-email')[0], false);

/* ---- 銀行振込の一連（ここが壊れると入金しても永久に落とせない）---- */
$bank_app = kapp_find_app('app0001');
$r = kapp_create_order('carol', $bank_app, '株式会社キャロル', '', 'bank', 'Keiri@Carol.co.JP');
$cid = $r[1];
check('振込注文は未入金で始まる', kapp_find_order('carol', $cid)['status'], 'unpaid');
check('振込直後は落とせない', kapp_has_paid('carol', 'app0001'), false);
check('メールアドレスを保存している', kapp_find_order('carol', $cid)['email'], 'keiri@carol.co.jp');

// 管理者は、購入者本人でなくても入金を記録できる
$res = kapp_admin_mark_paid($cid, '2026-08-05 振込確認');
check('管理者が入金を記録できる', $res[0], true);
check('入金後は落とせる', kapp_has_paid('carol', 'app0001'), true);
check('手動である印が残る', kapp_find_order('carol', $cid)['paid_by'], 'admin');
check('メモが残る', kapp_find_order('carol', $cid)['paid_note'], '2026-08-05 振込確認');

// 二重に押しても壊れない
check('入金済みを再度押しても増えない', kapp_admin_mark_paid($cid, '')[0], false);

// 取り消し
check('取り消せる', kapp_admin_unmark_paid($cid)[0], true);
check('取り消すと落とせない', kapp_has_paid('carol', 'app0001'), false);

// PayPal決済済みは取り消させない（決済の記録と食い違うため）
$r2 = kapp_create_order('dave', $bank_app, '株式会社デイブ', '', 'paypal', 'dave@example.test');
kapp_mark_paid('dave', $r2[1], 'PAYPAL-ABC');
check('PayPal決済済みは取り消せない', kapp_admin_unmark_paid($r2[1])[0], false);
check('PayPal決済済みのままである', kapp_find_order('dave', $r2[1])['status'], 'paid');

// 全注文は管理者用。ここが本人限定だと入金確認ができない
check('全注文を引ける', count(kapp_all_orders()) >= 2, true);
check('IDだけで引ける（本人でなくても）', kapp_find_order_any($cid)['billing_name'], '株式会社キャロル');

// 宛先が無ければ送らない（誤送信しない）
check('宛先なしでは送信しない', kapp_send_paid_mail(array('email' => '')), false);
check('不正な宛先では送信しない', kapp_send_paid_mail(array('email' => 'not-an-email')), false);

/* ---- 価格ごとの本数の上限（2026-12-12「今の限定価格で各1個づつ」）---- */
$lim = $app; $lim['id'] = 'app0003'; $lim['name'] = '限定価格の商品'; $lim['price'] = 5000; unset($lim['price_limit']);
kapp_save_app($lim);
$lim = kapp_find_app('app0003');
check('上限の対象になる', kapp_limit_applies($lim), true);
check('無料は対象外', kapp_left_at_price(kapp_find_app('app0002')), null);
check('最初は残り1本', kapp_left_at_price($lim), 1);
$spam = kapp_create_order('', $lim, 'spam', '', 'bank', 'x@example.test', '', 'no-japanese');
check('いたずら判定は数えない', kapp_left_at_price($lim), 1);
$e1 = kapp_create_order('', $lim, '株式会社エー', '', 'bank', 'a@example.test');
check('1本目は注文できる', $e1[0], true);
check('注文が入ると残り0本（入金前でも）', kapp_left_at_price($lim), 0);
$e2 = kapp_create_order('', $lim, '株式会社ビー', '', 'bank', 'b@example.test');
check('2本目はこの価格では注文できない', $e2[0], false);
check('取り消せる（未入金）', kapp_admin_cancel_order($e1[1])[0], true);
check('取り消すと枠が戻る', kapp_left_at_price($lim), 1);
check('取り消した注文は入金にできない', kapp_admin_mark_paid($e1[1], '')[0], false);
check('取り消した注文は PayPal でも払えない', kapp_mark_paid('', $e1[1], 'PAYPAL-X', kapp_find_order_any($e1[1])['token'])[0], false);
$e3 = kapp_create_order('', $lim, '株式会社シー', '', 'bank', 'c@example.test');
kapp_admin_mark_paid($e3[1], '');
check('入金済みは取り消せない', kapp_admin_cancel_order($e3[1])[0], false);
check('売れたあとは残り0本', kapp_left_at_price($lim), 0);
$lim['price'] = 10000; kapp_save_app($lim);
check('価格を上げると新しい価格で残り1本', kapp_left_at_price(kapp_find_app('app0003')), 1);

/* 後片付け */
foreach (array('sellers.json', 'apps.json', 'orders.json') as $f) { @unlink($tmp . '/' . $f); }
@rmdir($tmp . '/files');
@rmdir($tmp);

echo $failures === 0 ? "\nすべて期待どおり\n" : "\n{$failures} 件が期待と違う\n";
exit($failures === 0 ? 0 : 1);

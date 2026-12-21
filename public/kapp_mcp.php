<?php
/**
 * Kurage App Store — 取次店（販売代理店）の AI がつなぐ MCP の中身。
 *
 * 取次店は自分のサイトに商品を並べて紹介する。価格は売れるたびに上がるので、
 * 手で写したページはすぐ古くなる（2026-12-21 取次店のドラフト版で、3商品のうち
 * 2つが古い価格だった）。取次店の AI がここを読めば、商品・価格・残り本数・
 * 紹介リンク・自分の成約をいつでも最新で取れる。
 *
 * 【決まり】
 *  - 読むだけ。注文・入金・価格・台帳は、ここからは何も変えられない。
 *  - 決済は当社の注文ページで人が行う（取次店のサイトに決済を置かない）。
 *  - 成約の一覧に、お客様の名前・連絡先・メールは出さない
 *    （代理店の画面 vibe-agent.php・成約の通知メールと同じ決まり）。
 *  - 手数料の率・紹介リンクの決まりは kapp_lib.php のものをそのまま使う。
 *    ここで別の計算を持たない（食い違うと支払いで揉める）。
 *
 * 【鍵】
 *  取次店ごとの鍵は「<𝕏のID>.<HMAC>」。台帳に鍵を持たない（代理店の台帳は
 *  kurage 側が正で、ここでは読むだけ）。取扱中でなくなった代理店の鍵は、
 *  台帳を引いた時点で通らなくなる。全員の鍵を替えるときは KAPP_MCP_SECRET を替える。
 *
 * PHP 5.x でも動く構文だけを使う（kapp_lib.php と同じ）。
 */
require_once __DIR__ . '/kapp_lib.php';
require_once __DIR__ . '/kapp_usecases.php';
require_once __DIR__ . '/kapp_categories.php';

define('KAPP_MCP_VERSION', '1.0.0');
define('KAPP_MCP_BASE', 'https://kappstore.exbridge.jp/');
if (!defined('KAPP_MCP_URL')) { define('KAPP_MCP_URL', KAPP_MCP_BASE . 'mcp'); }

/* ---------------- 鍵 ---------------- */

/** 鍵を出せる状態か（設定に秘密が入っているか）。 */
function kapp_mcp_ready() {
    return defined('KAPP_MCP_SECRET') && strlen((string)KAPP_MCP_SECRET) >= 32;
}

/** 取次店の鍵。取扱中の代理店でなければ空。 */
function kapp_mcp_key_for($handle) {
    if (!kapp_mcp_ready()) { return ''; }
    $h = kapp_norm_user($handle);
    if (!kapp_find_agent($h)) { return ''; }
    return $h . '.' . substr(hash_hmac('sha256', 'kapp-mcp|' . $h, (string)KAPP_MCP_SECRET), 0, 40);
}

/** 鍵から取次店の 𝕏 のIDを返す。合わない・取扱中でないときは空。 */
function kapp_mcp_agent_from_key($key) {
    $key = trim((string)$key);
    if ($key === '' || !kapp_mcp_ready()) { return ''; }
    if (!preg_match('/^([0-9a-z_]{1,20})\.([0-9a-f]{40})$/', $key, $m)) { return ''; }
    $want = kapp_mcp_key_for($m[1]);
    if ($want === '' || !hash_equals($want, $key)) { return ''; }
    return $m[1];
}

/* ---------------- 商品 ---------------- */

/** 紹介元を付けた URL。$agent が空なら元のまま。 */
function kapp_mcp_ref_url($url, $agent) {
    if ($agent === '') { return $url; }
    $frag = '';
    $p = strpos($url, '#');
    if ($p !== false) { $frag = substr($url, $p); $url = substr($url, 0, $p); }
    return $url . (strpos($url, '?') === false ? '?' : '&') . 'agent=' . rawurlencode($agent) . $frag;
}

/** 商品1件を、取次店のサイトに載せるのに要る形にする。 */
function kapp_mcp_product($app, $orders, $agent, $full) {
    $dev  = !empty($app['dev']);
    $p    = kapp_price_parts(isset($app['price']) ? $app['price'] : 0);
    $left = kapp_left_at_price($app, $orders);
    $free = ((int)$p['total'] === 0);
    $service  = !$dev && !empty($app['service_url']);
    $external = !$dev && !$service && empty($app['file']);   // 配布ファイルを持たない＝公式サイトで配布する掲載
    // 商品ページのボタンと同じ順で決める（app.php）
    if ($dev)                { $buy = 'contact'; }
    elseif ($service)        { $buy = 'apply_on_service_page'; }
    elseif ($external)       { $buy = 'official_site'; }
    elseif ($free)           { $buy = 'free_download'; }
    elseif ($left === 0)     { $buy = 'sold_out_at_this_price'; }
    else                     { $buy = 'order'; }
    $status = $dev ? 'in_development' : ($left === 0 ? 'sold_out_at_this_price' : 'available');
    // この店の注文として入り、手数料の対象になるのは、注文ページで買う有料の商品だけ
    $orderable = ($buy === 'order' || $buy === 'sold_out_at_this_price');
    $page = KAPP_MCP_BASE . 'app.php?id=' . rawurlencode($app['id']);
    $cats = array();
    $all  = kapp_categories();
    foreach (kapp_categories_of($app['id']) as $slug) { $cats[] = array('slug' => $slug, 'name' => $all[$slug]['name']); }
    $out = array(
        'id'         => $app['id'],
        'name'       => $app['name'],
        'short_name' => kapp_short_name($app),
        'summary'    => isset($app['summary']) ? $app['summary'] : '',
        'categories' => $cats,
        'status'     => $status,
        // order=注文ページで買う / sold_out_at_this_price=次の価格を待つ / free_download=無料 /
        // apply_on_service_page=サービスの申込みページ / official_site=公式サイトで配布 / contact=お問い合わせ
        'how_to_buy' => $buy,
        // 開発中の商品は価格が決まっていないので出さない（catalog.json と同じ）
        'price_excl_tax_jpy' => $dev ? null : $p['amount'],
        'price_incl_tax_jpy' => $dev ? null : $p['total'],
        // この価格で残り何本か（null は本数の上限の対象外）。0 になると価格が上がる
        'remaining_at_this_price' => $left,
        'page_url'   => $page,
        'demo_url'   => !empty($app['demo_url']) ? $app['demo_url'] : null,
        'image'      => !empty($app['image']) ? KAPP_MCP_BASE . 'kapp_media/' . rawurlencode($app['image']) : null,
        // 手数料の対象は、この店の注文ページで買う有料の商品だけ（それ以外は null）
        'commission_jpy_excl_tax' => $orderable ? (int)floor($p['amount'] * KAPP_AGENT_RATE) : null,
        'updated_at' => date('c', isset($app['updated_at']) ? (int)$app['updated_at']
                                  : (isset($app['created_at']) ? (int)$app['created_at'] : 0)),
    );
    if ($agent !== '') {
        // 取次店のサイトのボタンに貼るリンク。説明ページ経由と、注文ページ直行の2つ
        $out['referral_page_url'] = kapp_mcp_ref_url($page, $agent);
        $out['referral_order_url'] = ($buy === 'order')
            ? kapp_mcp_ref_url(KAPP_MCP_BASE . 'order.php?id=' . rawurlencode($app['id']), $agent) : null;
    }
    if ($full) {
        $out['use_case']  = kapp_use_case_of($app['id']);
        $out['seo_title'] = isset($app['seo_title']) ? $app['seo_title'] : null;
        $out['body']      = isset($app['body']) ? (string)$app['body'] : '';
        $out['license']   = $dev ? null : 'MIT';
        $out['includes']  = $dev ? array() : array('source_code', 'claude_code_manual', 'install_guide');
        $out['requires']  = $dev ? null : 'PHP rental server (no DB, no Composer, no npm)';
        $out['guide_url'] = !empty($app['guide_url']) ? $app['guide_url'] : null;
        $out['legal']     = kapp_mcp_legal();
    }
    return $out;
}

function kapp_mcp_legal() {
    return array(
        'seller_of_record' => '株式会社エクスブリッジ（お客様との契約・請求・決済は当社が行います）',
        'tokusho_url'      => 'https://kurage.exbridge.jp/tokusho.php',
        'terms_url'        => 'https://kurage.exbridge.jp/terms.html',
        'company_url'      => 'https://exbridge.jp/',
        'contact_url'      => 'https://exbridge.jp/contact.php',
    );
}

/** 語がすべて含まれるか（名前・要約・用途・本文）。 */
function kapp_mcp_match($app, $words) {
    if (!$words) { return true; }
    $hay = (isset($app['name']) ? $app['name'] : '') . "\n" . (isset($app['summary']) ? $app['summary'] : '') . "\n"
         . kapp_use_case_of($app['id']) . "\n" . (isset($app['body']) ? $app['body'] : '')
         . "\n" . (isset($app['seo_title']) ? $app['seo_title'] : '');
    foreach ($words as $w) {
        if ($w === '') { continue; }
        $hit = function_exists('mb_stripos') ? mb_stripos($hay, $w, 0, 'UTF-8') : stripos($hay, $w);
        if ($hit === false) { return false; }
    }
    return true;
}

/* ---------------- 道具 ---------------- */

function kapp_mcp_tools() {
    $obj = new stdClass();
    return array(
        array('name' => 'kapp_program',
              'description' => 'Kurage App Store の取次（紹介）の条件を読む。販売手数料の率・紹介リンクの決まり・お支払い・取次店のサイトに書くときの決まり・特定商取引法と利用規約の URL・分野の一覧が返る。最初に1回読むこと。',
              'inputSchema' => array('type' => 'object', 'properties' => $obj)),
        array('name' => 'kapp_products',
              'description' => '商品の一覧を読む（価格・この価格での残り本数・状態・説明ページ・デモ・画像）。価格は売れるたびに上がるので、取次店のサイトに価格を書くときは、覚えている値を使わずに毎回これで読み直す。鍵でつないでいるときは、紹介元の入ったリンク（referral_page_url・referral_order_url）も返る。',
              'inputSchema' => array('type' => 'object', 'properties' => array(
                  'q'        => array('type' => 'string', 'description' => '探す語（空白で区切ると、すべてを含むもの。名前・説明・用途から探す）'),
                  'category' => array('type' => 'string', 'description' => '分野の slug（kapp_program の categories にあるもの）'),
                  'ids'      => array('type' => 'array', 'items' => array('type' => 'string'), 'description' => '商品IDで絞る（自分のサイトに載せている商品の価格を読み直すとき）'),
                  'limit'    => array('type' => 'integer', 'description' => '返す件数（既定 30・最大 200）'),
                  'offset'   => array('type' => 'integer', 'description' => '何件目から（既定 0）')))),
        array('name' => 'kapp_product',
              'description' => '商品1件をくわしく読む（説明の全文・用途・同梱物・動かす環境・ライセンス・特定商取引法と利用規約の URL）。取次店のサイトの商品ページを作る・直すときに使う。',
              'inputSchema' => array('type' => 'object', 'properties' => array(
                  'id' => array('type' => 'string', 'description' => '商品ID（kapp_products の id。説明ページの URL でもよい）')),
                  'required' => array('id'))),
        array('name' => 'kapp_referral_link',
              'description' => '当社のページの URL に紹介元を付けた、紹介リンクを作る。商品のほか、店のトップや分野のページにも付けられる。このリンクを踏んだブラウザに紹介元を30日覚え、その間のご注文が取次店のご紹介として記録される（先に踏まれたリンクが有効）。鍵でつないでいるときだけ使える。',
              'inputSchema' => array('type' => 'object', 'properties' => array(
                  'url' => array('type' => 'string', 'description' => '紹介したいページの URL（kappstore.exbridge.jp の中のページ）。省くと店のトップ')))),
        array('name' => 'kapp_my_sales',
              'description' => '自分（この鍵の取次店）のご紹介で入ったご注文と販売手数料を読む。お客様の名前・連絡先は返らない。成約が確定するのは、ご入金を確認したとき（status が paid）。鍵でつないでいるときだけ使える。',
              'inputSchema' => array('type' => 'object', 'properties' => array(
                  'since' => array('type' => 'string', 'description' => 'この日以降のご注文だけ（YYYY-MM-DD・省くと全部）'),
                  'limit' => array('type' => 'integer', 'description' => '返す件数（既定 50・最大 500・新しい順）')))),
    );
}

function kapp_mcp_need_key() {
    return array(false, 'この道具は、取次店の鍵でつないでいるときだけ使えます。鍵は ' . KAPP_MCP_URL
        . ' を 𝕏 でログインして開くと出ます（取次店の登録は https://kurage.exbridge.jp/reseller.html から）。');
}

/** @return array(成功したか, 返す値(配列) か エラー文) */
function kapp_mcp_call($name, $a, $agent) {
    if (!is_array($a)) { $a = array(); }
    switch ($name) {

    case 'kapp_program':
        $cats = array();
        foreach (kapp_categories() as $slug => $c) {
            $cats[] = array('slug' => $slug, 'name' => $c['name'], 'url' => kapp_category_url($slug), 'products' => count($c['ids']));
        }
        return array(true, array(
            'store'       => 'Kurage App Store',
            'store_url'   => KAPP_MCP_BASE,
            'connected_as' => $agent !== '' ? $agent : null,
            'commission'  => array(
                'rate'  => (float)KAPP_AGENT_RATE,
                'basis' => 'ご成約の本体価格（税別）に対する率。お支払いのときに消費税を足します。無料の商品には出ません。',
                'confirmed_when' => 'お客様のご入金を当社が確認したとき（ご注文だけでは確定しません）',
                'payout' => 'ご入金の確認から10営業日以内に、ご登録の口座へお振込みします。確定したときは、ご登録のメールアドレスへお知らせします。',
                'statement_url' => 'https://kurage.exbridge.jp/vibe-agent.php',
            ),
            'referral' => array(
                'how'    => '当社のページの URL に agent=<取次店の𝕏のID> を付けたリンクを、取次店のサイトのボタンに貼ります（kapp_products の referral_page_url・referral_order_url、または kapp_referral_link）。',
                'window' => 'リンクを踏んだブラウザに紹介元を' . (int)KAPP_REF_DAYS . '日覚えます。先に踏まれたリンクが有効です。取次店が先にお客様の 𝕏 をご登録済みのときは、そちらが優先です。',
                'requires' => '取扱中の取次店だけが記録されます。登録・審査は reseller.html から。',
                'register_url' => 'https://kurage.exbridge.jp/reseller.html',
            ),
            'rules_for_reseller_sites' => array(
                '価格・残り本数は、載せる前と定期的に kapp_products で読み直す（売れるたびに価格が上がります）。',
                '価格は当社の価格のまま載せる（取次では、売値を変えられません）。',
                '決済は当社の注文ページで行う。取次店のサイトに決済の画面やコードを置かない。',
                'お客様との契約・請求・決済の相手は株式会社エクスブリッジであることと、特定商取引法に基づく表記へのリンクを、購入ボタンの近くに書く。',
                '商品の説明は、返ってきた文にあることだけを書く（無い機能・無い保証を足さない）。',
            ),
            'payment_methods' => array('paypal', 'bank_transfer'),
            'legal'      => kapp_mcp_legal(),
            'categories' => $cats,
        ));

    case 'kapp_products':
        $words = array();
        $q = isset($a['q']) ? trim((string)$a['q']) : '';
        if ($q !== '') { $words = preg_split('/[\s\x{3000}]+/u', $q, -1, PREG_SPLIT_NO_EMPTY); }
        $cat = isset($a['category']) ? trim((string)$a['category']) : '';
        $cat_ids = null;
        if ($cat !== '') {
            $all = kapp_categories();
            if (!isset($all[$cat])) { return array(false, '分野が見つかりません: ' . $cat . '（kapp_program の categories の slug を渡してください）'); }
            $cat_ids = $all[$cat]['ids'];
        }
        $ids = null;
        if (isset($a['ids']) && is_array($a['ids']) && $a['ids']) { $ids = array_map('strval', $a['ids']); }
        $limit  = isset($a['limit']) ? (int)$a['limit'] : 30;
        if ($limit < 1) { $limit = 30; }
        if ($limit > 200) { $limit = 200; }
        $offset = isset($a['offset']) ? max(0, (int)$a['offset']) : 0;
        $orders = kapp_orders_all();
        $hits = array();
        foreach (kapp_apps_published() as $app) {
            if ($cat_ids !== null && !in_array($app['id'], $cat_ids, true)) { continue; }
            if ($ids !== null && !in_array($app['id'], $ids, true)) { continue; }
            if (!kapp_mcp_match($app, $words)) { continue; }
            $hits[] = $app;
        }
        $list = array();
        foreach (array_slice($hits, $offset, $limit) as $app) { $list[] = kapp_mcp_product($app, $orders, $agent, false); }
        return array(true, array(
            'as_of'    => date('c'),
            'total'    => count($hits),
            'offset'   => $offset,
            'returned' => count($list),
            'connected_as' => $agent !== '' ? $agent : null,
            'note'     => '価格は税別（price_excl_tax_jpy）と税込（price_incl_tax_jpy）の両方です。remaining_at_this_price が 0 の商品は、いまの価格では注文できません。',
            'products' => $list,
        ));

    case 'kapp_product':
        $id = isset($a['id']) ? trim((string)$a['id']) : '';
        if (preg_match('/[?&]id=([0-9a-f]{8,32})/', $id, $m)) { $id = $m[1]; }
        if (!preg_match('/^[0-9a-f]{8,32}$/', $id)) { return array(false, '商品ID（kapp_products の id）を渡してください'); }
        $app = kapp_find_app($id);
        if (!$app || !isset($app['status']) || $app['status'] !== 'published') { return array(false, '商品が見つかりません: ' . $id); }
        $out = kapp_mcp_product($app, kapp_orders_all(), $agent, true);
        $out['as_of'] = date('c');
        return array(true, $out);

    case 'kapp_referral_link':
        if ($agent === '') { return kapp_mcp_need_key(); }
        $url = isset($a['url']) ? trim((string)$a['url']) : '';
        if ($url === '') { $url = KAPP_MCP_BASE; }
        $u = parse_url($url);
        $host = (is_array($u) && isset($u['host'])) ? strtolower($u['host']) : '';
        $scheme = (is_array($u) && isset($u['scheme'])) ? strtolower($u['scheme']) : '';
        if ($scheme !== 'https' || $host !== 'kappstore.exbridge.jp' || !empty($u['user']) || preg_match('/[\x00-\x20\\\\]/', $url)) {
            return array(false, '紹介リンクにできるのは https://kappstore.exbridge.jp/ の中のページだけです');
        }
        // すでに付いている agent= は外してから付け直す（他人の紹介元を残さない）
        $url = preg_replace('/([?&])agent=[^&#]*(&|(?=#)|$)/', '$1', $url);
        $url = preg_replace('/[?&](?=#|$)/', '', $url);
        return array(true, array(
            'agent' => $agent,
            'referral_url' => kapp_mcp_ref_url($url, $agent),
            'window_days'  => (int)KAPP_REF_DAYS,
        ));

    case 'kapp_my_sales':
        if ($agent === '') { return kapp_mcp_need_key(); }
        $since = 0;
        if (isset($a['since']) && trim((string)$a['since']) !== '') {
            if (!preg_match('/^\d{4}-\d{2}-\d{2}$/', trim((string)$a['since']))) { return array(false, 'since は YYYY-MM-DD で渡してください'); }
            $since = strtotime(trim((string)$a['since']) . ' 00:00:00');
        }
        $limit = isset($a['limit']) ? (int)$a['limit'] : 50;
        if ($limit < 1) { $limit = 50; }
        if ($limit > 500) { $limit = 500; }
        $rows = array();
        $sum = array('orders' => 0, 'confirmed' => 0, 'confirmed_fee_excl_tax_jpy' => 0, 'confirmed_fee_incl_tax_jpy' => 0,
                     'waiting_payment' => 0, 'waiting_fee_excl_tax_jpy' => 0);
        foreach (array_reverse(kapp_orders_all()) as $o) {
            if (!is_array($o) || empty($o['agent']) || kapp_norm_user($o['agent']) !== $agent) { continue; }
            if (!empty($o['spam'])) { continue; }   // いたずらと判定した注文は成約にならない
            $at = (int)(isset($o['created_at']) ? $o['created_at'] : 0);
            if ($since && $at < $since) { continue; }
            $status = isset($o['status']) ? (string)$o['status'] : 'unpaid';
            $amount = (int)(isset($o['amount']) ? $o['amount'] : 0);
            $rate   = isset($o['agent_rate']) ? (float)$o['agent_rate'] : 0.0;
            $fee    = (int)floor($amount * $rate);
            if ($fee > $amount) { $fee = $amount; }
            $fee_total = $fee + (int)floor($fee * KAPP_TAX_RATE);
            if ($status === 'cancelled') { $fee = 0; $fee_total = 0; }
            $sum['orders']++;
            if ($status === 'paid') {
                $sum['confirmed']++; $sum['confirmed_fee_excl_tax_jpy'] += $fee; $sum['confirmed_fee_incl_tax_jpy'] += $fee_total;
            } elseif ($status !== 'cancelled') {
                $sum['waiting_payment']++; $sum['waiting_fee_excl_tax_jpy'] += $fee;
            }
            if (count($rows) >= $limit) { continue; }
            $rows[] = array(
                'order_no'   => isset($o['invoice_no']) ? (string)$o['invoice_no'] : '',
                'ordered_at' => date('c', $at),
                'product_id' => isset($o['app_id']) ? (string)$o['app_id'] : '',
                'product'    => isset($o['app_name']) ? (string)$o['app_name'] : '',
                'status'     => $status,   // unpaid=ご入金待ち / paid=成約確定 / cancelled=取消
                'paid_at'    => !empty($o['paid_at']) ? date('c', (int)$o['paid_at']) : null,
                'amount_excl_tax_jpy' => $amount,
                'commission_rate'     => $rate,
                'commission_excl_tax_jpy' => $fee,
                'commission_incl_tax_jpy' => $fee_total,
            );
        }
        return array(true, array(
            'as_of'   => date('c'),
            'agent'   => $agent,
            'summary' => $sum,
            'note'    => '成約が確定するのは status が paid のものです。お振込みの明細は https://kurage.exbridge.jp/vibe-agent.php でご確認ください。',
            'orders'  => $rows,
        ));
    }
    return array(false, '不明な道具です: ' . $name);
}

/* ---------------- JSON-RPC ---------------- */

/**
 * JSON-RPC のメッセージ1つを処理する。返すものが無い（通知）ときは null。
 */
function kapp_mcp_handle($req, $agent) {
    if (!is_array($req) || !isset($req['method'])) {
        return array('jsonrpc' => '2.0', 'id' => null, 'error' => array('code' => -32600, 'message' => 'Invalid Request'));
    }
    $id     = array_key_exists('id', $req) ? $req['id'] : null;
    $method = (string)$req['method'];
    $params = (isset($req['params']) && is_array($req['params'])) ? $req['params'] : array();
    if (!array_key_exists('id', $req)) { return null; }   // 通知には返さない
    switch ($method) {
        case 'initialize':
            return array('jsonrpc' => '2.0', 'id' => $id, 'result' => array(
                'protocolVersion' => isset($params['protocolVersion']) ? (string)$params['protocolVersion'] : '2025-03-26',
                'capabilities' => array('tools' => new stdClass()),
                'serverInfo'   => array('name' => 'kappstore', 'version' => KAPP_MCP_VERSION),
                'instructions' => 'Kurage App Store（株式会社エクスブリッジの業務システムの店）の取次店の窓口です。読むだけで、注文や価格は変えられません。'
                    . '最初に kapp_program で取次の条件と決まりを読んでください。商品の価格は売れるたびに上がるので、サイトに載せる前に必ず kapp_products で読み直し、覚えている価格を使わないでください。'
                    . '購入ボタンには、返ってきた紹介リンク（referral_page_url・referral_order_url）を貼ります。決済は当社の注文ページで行い、取次店のサイトに決済を置きません。'
                    . ($agent !== '' ? '取次店 @' . $agent . ' としてつながっています。' : '鍵なしでつながっています（商品と条件は読めます。紹介リンクと成約の確認には取次店の鍵が要ります）。'),
            ));
        case 'ping':
            return array('jsonrpc' => '2.0', 'id' => $id, 'result' => new stdClass());
        case 'tools/list':
            return array('jsonrpc' => '2.0', 'id' => $id, 'result' => array('tools' => kapp_mcp_tools()));
        case 'tools/call':
            $name = isset($params['name']) ? (string)$params['name'] : '';
            $args = (isset($params['arguments']) && is_array($params['arguments'])) ? $params['arguments'] : array();
            $r = kapp_mcp_call($name, $args, $agent);
            $text = is_string($r[1]) ? $r[1]
                  : json_encode($r[1], JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_PRETTY_PRINT);
            return array('jsonrpc' => '2.0', 'id' => $id, 'result' => array(
                'content' => array(array('type' => 'text', 'text' => $text)),
                'isError' => !$r[0],
            ));
        case 'resources/list':
            return array('jsonrpc' => '2.0', 'id' => $id, 'result' => array('resources' => array()));
        case 'prompts/list':
            return array('jsonrpc' => '2.0', 'id' => $id, 'result' => array('prompts' => array()));
    }
    return array('jsonrpc' => '2.0', 'id' => $id, 'error' => array('code' => -32601, 'message' => 'Method not found: ' . $method));
}

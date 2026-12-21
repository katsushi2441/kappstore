<?php
/**
 * Kurage App Store — 取次店（販売代理店）の AI がつなぐ MCP の入口。/mcp で配信（.htaccess で rewrite）。
 *
 *   POST /mcp   MCP（Streamable HTTP・JSON-RPC 2.0）。応答は JSON で1回返す（常駐もセッションも持たない）
 *   GET  /mcp   ブラウザ向けの案内。取次店が 𝕏 でログインして開くと、自分の鍵とつなぎ方が出る
 *
 * 鍵は次のどれかで渡す:
 *   X-Kapp-Key: <鍵> ／ /mcp?key=<鍵>
 *   （Authorization: Bearer も見るが、heteml のこの契約では PHP に届かない。2026-12-21 実測。案内には書かない）
 * 鍵なしでも商品と条件は読める（catalog.json と同じ公開の情報）。
 * 紹介リンクと成約の確認は、鍵が要る。受託制作（kurage 側）のプラン・紹介リンク・成約も返す。中身は kapp_mcp.php。
 */
date_default_timezone_set('Asia/Tokyo');

$method = isset($_SERVER['REQUEST_METHOD']) ? strtoupper((string)$_SERVER['REQUEST_METHOD']) : 'GET';
$accept = isset($_SERVER['HTTP_ACCEPT']) ? strtolower((string)$_SERVER['HTTP_ACCEPT']) : '';

/* ---------------- 機械（MCP のクライアント） ---------------- */

if ($method !== 'GET' || (strpos($accept, 'text/event-stream') !== false && strpos($accept, 'text/html') === false)) {
    header('Access-Control-Allow-Origin: *');
    header('Access-Control-Allow-Headers: Content-Type, Authorization, X-Kapp-Key, Mcp-Session-Id, Mcp-Protocol-Version, Accept');
    header('Access-Control-Allow-Methods: POST, GET, OPTIONS');
    header('X-Robots-Tag: noindex');
    header('Cache-Control: no-store');
    if ($method === 'OPTIONS') { http_response_code(204); exit; }
    if ($method !== 'POST') {
        // サーバーから送る通知は無いので、SSE の待ち受け（GET）は開かない
        header('Allow: POST, OPTIONS');
        http_response_code(405);
        exit;
    }

    require_once __DIR__ . '/kapp_lib.php';
    if (file_exists(__DIR__ . '/kapp_config.php')) { require_once __DIR__ . '/kapp_config.php'; }
    require_once __DIR__ . '/kapp_mcp.php';

    header('Content-Type: application/json; charset=utf-8');
    $send = function ($code, $body) {
        http_response_code($code);
        echo json_encode($body, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
        exit;
    };

    // 鍵。渡されたのに合わないときは、鍵なし扱いにせず 401 で知らせる
    // （鍵が切れたことに気づかないまま、紹介元の無いリンクを貼り続けさせない）
    $key = '';
    // Authorization が届く環境に移したときのために見ておく（書き換えの回数だけ REDIRECT_ が頭に付く）
    $auth = '';
    foreach ($_SERVER as $k => $v) {
        if (is_string($v) && $v !== '' && preg_match('/^(REDIRECT_)*HTTP_AUTHORIZATION$/', (string)$k)) { $auth = $v; break; }
    }
    if ($auth === '' && function_exists('apache_request_headers')) {
        foreach ((array)apache_request_headers() as $k => $v) {
            if (strtolower((string)$k) === 'authorization') { $auth = (string)$v; break; }
        }
    }
    if (preg_match('/^Bearer\s+(\S+)$/i', trim($auth), $m)) { $key = $m[1]; }
    if ($key === '' && isset($_SERVER['HTTP_X_KAPP_KEY'])) { $key = trim((string)$_SERVER['HTTP_X_KAPP_KEY']); }
    if ($key === '' && isset($_GET['key'])) { $key = trim((string)$_GET['key']); }
    $agent = '';
    if ($key !== '') {
        $agent = kapp_mcp_agent_from_key($key);
        if ($agent === '') {
            $send(401, array('jsonrpc' => '2.0', 'id' => null, 'error' => array('code' => -32001,
                'message' => '取次店の鍵が合いません。取扱中の取次店として ' . KAPP_MCP_URL . ' を開き、いまの鍵を確かめてください。')));
        }
    }

    $raw = file_get_contents('php://input', false, null, 0, 262145);
    if ($raw === false || strlen($raw) > 262144) {
        $send(413, array('jsonrpc' => '2.0', 'id' => null, 'error' => array('code' => -32600, 'message' => 'Request too large')));
    }
    $req = json_decode($raw, true);
    if (!is_array($req)) {
        $send(400, array('jsonrpc' => '2.0', 'id' => null, 'error' => array('code' => -32700, 'message' => 'Parse error')));
    }

    $is_batch = isset($req[0]) || $req === array();
    $out = array();
    foreach ($is_batch ? $req : array($req) as $one) {
        if ($is_batch && count($out) >= 50) { break; }
        $res = kapp_mcp_handle($one, $agent);
        if ($res !== null) { $out[] = $res; }
    }
    if (!$out) { http_response_code(202); exit; }   // 通知だけのとき
    $send(200, $is_batch ? $out : $out[0]);
}

/* ---------------- 人（ブラウザ） ---------------- */

require_once __DIR__ . '/kapp_boot.php';
require_once __DIR__ . '/kapp_mcp.php';
kapp_handle_auth_links('mcp');

$canonical = KAPP_MCP_URL;
$title = '取次店の AI をつなぐ（MCP）| Kurage App Store';
$desc  = 'Kurage App Store の取次店（販売代理店）のための MCP です。取次店の AI が、商品の最新の価格と残り本数・紹介リンク・ご紹介の成約を直接読めます。';
$my_agent = ($logged_in && kapp_find_agent($user)) ? $user : '';
$my_key   = $my_agent !== '' ? kapp_mcp_key_for($my_agent) : '';
if ($logged_in) { header('Cache-Control: no-store'); }

kapp_head($title, $desc, $canonical, $logged_in);
kapp_header('取次店の AI をつなぐ', $logged_in, $user, $is_seller, $is_admin);
?>
<main class="wrap narrow">
<section>
  <h1>取次店の AI をつなぐ（MCP）</h1>
  <?php echo kapp_news_share_box('Kurage App Store｜取次店の AI をつなぐ（MCP）',
      '取次店の AI が、商品の最新の価格と残り本数・紹介リンク・ご紹介の成約を直接読めます。', $canonical, 'mcp'); ?>
  <p class="lead">Kurage App Store の商品は、売れるたびに価格が上がります。
    取次店さまのサイトに手で写した価格は、すぐに古くなります。
    お使いの AI（Claude Code など）をここにつなぐと、AI が最新の価格・残り本数・紹介リンクを自分で読み、サイトを直せます。
    受託制作（バイブプロトタイプ制作・バイブOSS・バイブカスタマイズ）のプランと紹介リンク、ご紹介の成約も同じ窓口で読めます。</p>

  <div class="card">
    <h2 style="margin-top:0">つなぐ先</h2>
    <p style="word-break:break-all;font-weight:800"><?php echo kapp_h(KAPP_MCP_URL); ?></p>
    <p style="font-size:13.5px">MCP（Streamable HTTP）です。鍵なしでも、商品と取次の条件は読めます。
      紹介リンクとご紹介の成約を読むには、取次店さまごとの鍵が要ります。</p>
  </div>

  <div class="card">
    <h2 style="margin-top:0">取次店さまの鍵</h2>
<?php if ($my_key !== ''): ?>
    <p>取次店 <b>@<?php echo kapp_h($my_agent); ?></b> さまの鍵です。この鍵で、ご自身の成約が読めます。ほかの方に渡さないでください。</p>
    <p style="word-break:break-all;background:#f1f5f7;border-radius:8px;padding:10px 12px;font-family:monospace;font-size:13px"><?php echo kapp_h($my_key); ?></p>
    <p style="font-size:13.5px;margin-bottom:4px"><b>Claude Code でつなぐ</b></p>
    <pre style="white-space:pre-wrap;word-break:break-all;background:#12202f;color:#eaf3f7;border-radius:8px;padding:12px;font-size:12.5px">claude mcp add --transport http kappstore <?php echo kapp_h(KAPP_MCP_URL); ?> --header "X-Kapp-Key: <?php echo kapp_h($my_key); ?>"</pre>
    <p style="font-size:13.5px;margin-bottom:4px"><b>URL しか入れられない AI でつなぐ</b></p>
    <pre style="white-space:pre-wrap;word-break:break-all;background:#12202f;color:#eaf3f7;border-radius:8px;padding:12px;font-size:12.5px"><?php echo kapp_h(KAPP_MCP_URL . '?key=' . $my_key); ?></pre>
<?php elseif ($my_agent !== ''): ?>
    <p>鍵の準備ができていません。お手数ですが、<a href="https://exbridge.jp/contact.php#ref=kappstore-mcp">お問い合わせ</a>からご連絡ください。</p>
<?php elseif ($logged_in): ?>
    <p>@<?php echo kapp_h($user); ?> さまは、取扱中の取次店としてのご登録がまだありません。
      <a href="https://kurage.exbridge.jp/reseller.html#ref=kappstore-mcp">販売代理店の募集要項</a>からご申請ください。
      ご登録が済むと、このページに鍵が出ます。</p>
<?php else: ?>
    <p>取次店さまは、𝕏 でログインすると、ご自身の鍵とつなぎ方がここに出ます。</p>
    <p><a class="btn" href="?login=1">𝕏 でログイン</a>
      <a class="btn ghost" href="https://kurage.exbridge.jp/reseller.html#ref=kappstore-mcp">取次店に登録する</a></p>
<?php endif; ?>
  </div>

  <div class="card">
    <h2 style="margin-top:0">AI ができること</h2>
    <table class="kv" style="min-width:0">
<?php foreach (kapp_mcp_tools() as $t): ?>
      <tr><th style="white-space:nowrap;font-family:monospace;font-size:13px"><?php echo kapp_h($t['name']); ?></th>
        <td style="font-size:13.5px"><?php echo kapp_h($t['description']); ?></td></tr>
<?php endforeach; ?>
    </table>
    <p style="font-size:13.5px">どれも読むだけです。注文・価格・台帳は、AI からは変えられません。
      ご成約の一覧に、お客様のお名前や連絡先は出ません。</p>
  </div>

  <div class="card">
    <h2 style="margin-top:0">取次店さまのサイトでの決まり</h2>
    <ul style="font-size:14px;padding-left:1.2em">
      <li>購入ボタンには、AI が返す紹介リンクを貼ります。決済は当社の注文ページで行い、取次店さまのサイトに決済は置きません。</li>
      <li>価格は当社の価格のまま載せます。載せる前に、AI に読み直させてください。</li>
      <li>お客様との契約・請求・決済の相手は株式会社エクスブリッジです。購入ボタンの近くに、
        <a href="https://kurage.exbridge.jp/tokusho.php">特定商取引法に基づく表記</a>へのリンクを置いてください。</li>
      <li>Kurage App Store の商品の販売手数料は、ご成約の本体価格（税別）の<?php echo (int)round(KAPP_AGENT_RATE * 100); ?>%です。
        受託制作の率は取次店さまの条件で決まり、鍵でつなぐと AI が読めます。条件は<a href="https://kurage.exbridge.jp/reseller.html#ref=kappstore-mcp">募集要項</a>のとおりです。</li>
    </ul>
  </div>
</section>
</main>
<?php kapp_footer();

<?php
// サイトマップ。公開中のアプリを全部載せる。
// 「Claude Codeが探してくる」導線が前提なので、機械可読な入口を最初から用意する。
require_once __DIR__ . '/kapp_lib.php';
header('Content-Type: application/xml; charset=utf-8');
$base = 'https://kappstore.exbridge.jp/';
echo '<?xml version="1.0" encoding="UTF-8"?>' . "\n";
echo '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' . "\n";
$fixed = array(array('', '1.0', 'daily'), array('sellers.php', '0.5', 'weekly'), array('helpdesk/', '0.8', 'weekly'));  // helpdesk/ = X-Direct Kurage 保守サービス（2026-12-17）
foreach ($fixed as $f) {
    echo "  <url><loc>" . htmlspecialchars($base . $f[0], ENT_QUOTES, 'UTF-8') . "</loc>"
       . "<changefreq>{$f[2]}</changefreq><priority>{$f[1]}</priority></url>\n";
}
// 分野ページ（2026-10-01）。中身は商品の追加で変わるので、載っている商品の最新の更新日を lastmod にする
require_once __DIR__ . '/kapp_categories.php';
$upd = array(); foreach (kapp_apps_published() as $a) { $upd[$a['id']] = (int)(isset($a['updated_at']) ? $a['updated_at'] : $a['created_at']); }
foreach (kapp_categories() as $cs => $cc) {
    $m = 0; foreach ($cc['ids'] as $i) { if (isset($upd[$i]) && $upd[$i] > $m) { $m = $upd[$i]; } }
    echo "  <url><loc>" . htmlspecialchars(kapp_category_url($cs), ENT_QUOTES, 'UTF-8') . "</loc>"
       . ($m ? "<lastmod>" . date('Y-m-d', $m) . "</lastmod>" : '') . "<changefreq>weekly</changefreq><priority>0.9</priority></url>\n";
}
// 買い手の質問と答え（kapp_answers.php）を足した商品は、そのファイルを置いた日も更新日に数える（2026-11-02）。
// 答えは台帳の外にあるので、台帳の updated_at だけだと Google・Gemini に「変わった」と伝わらなかった
require_once __DIR__ . '/kapp_answers.php';
$ans_m = (int)@filemtime(__DIR__ . '/kapp_answers.php');
foreach (kapp_apps_published() as $app) {
    $loc = $base . 'app.php?id=' . rawurlencode($app['id']);
    $t = isset($app['updated_at']) ? (int)$app['updated_at'] : (int)$app['created_at'];
    if ($ans_m > $t && kapp_answers_of($app['id'])) { $t = $ans_m; }
    $mod = date('Y-m-d', $t);
    echo "  <url><loc>" . htmlspecialchars($loc, ENT_QUOTES, 'UTF-8') . "</loc>"
       . "<lastmod>{$mod}</lastmod><changefreq>weekly</changefreq><priority>0.8</priority></url>\n";
}
// 取次店の AI がつなぐ MCP の案内（2026-12-21）。lastmod はページを直した日
echo "  <url><loc>{$base}mcp</loc><lastmod>" . date('Y-m-d', (int)@filemtime(__DIR__ . '/mcp.php')) . "</lastmod><changefreq>monthly</changefreq><priority>0.5</priority></url>\n";
// AI・IT・DXニュース（2026-11-07）。lastmod はデータを作り直した日・日ごとのページはその日
$nw = @json_decode((string)@file_get_contents(__DIR__ . '/kapp_data/news.json'), true);
if ($nw && !empty($nw['items'])) {
    $nmod = substr((string)$nw['generated_at'], 0, 10);
    foreach (array('news', 'news-ai', 'news-security', 'news-dx', 'news-bousai') as $nu) {
        echo "  <url><loc>{$base}{$nu}</loc><lastmod>{$nmod}</lastmod><changefreq>daily</changefreq><priority>0.8</priority></url>\n";
    }
    $days = array(); foreach ($nw['items'] as $x) { $days[$x['day']] = 1; }
    foreach (array_keys($days) as $dd) {
        echo "  <url><loc>{$base}news-{$dd}</loc><lastmod>{$dd}</lastmod><changefreq>monthly</changefreq><priority>0.5</priority></url>\n";
    }
}
// 業務の制度ニュース（2026-11-07）
$sd = @json_decode((string)@file_get_contents(__DIR__ . '/kapp_data/seido.json'), true);
if ($sd && !empty($sd['items'])) {
    $smod = substr((string)$sd['generated_at'], 0, 10);
    foreach (array('seido', 'seido-roumu', 'seido-joho', 'seido-shien', 'seido-torihiki', 'seido-tetsuzuki') as $su) {
        echo "  <url><loc>{$base}{$su}</loc><lastmod>{$smod}</lastmod><changefreq>daily</changefreq><priority>0.8</priority></url>\n";
    }
}
// 「2日(8時間)でエンジニアと一緒につくる AI業務システム」シリーズ（2026-12-03）。回を足したら配列にも足す
// 回の一覧は kapp_2days_episodes.php から作る（2026-12-05 第11弾から。手で足し忘れない）
// lastmod は回ごとの実際の更新日: 回の画像フォルダ（assets/2days/<回>/）の中でいちばん新しいファイルの日付（2026-12-06〜。一律の日付をやめた）
$d2_eps = require __DIR__ . '/kapp_2days_episodes.php'; $d2_all = '2026-12-03';
$d2_mod = function ($k) { $t = 0; foreach (glob(__DIR__ . '/assets/2days/' . $k . '/*') ?: array() as $f) { $t = max($t, (int)@filemtime($f)); } return $t ? date('Y-m-d', $t) : '2026-12-03'; };
$d2_rows = array();
foreach (array_keys($d2_eps) as $k) { $m = $d2_mod($k); if (!empty($d2_eps[$k]['video']['date']) && $d2_eps[$k]['video']['date'] > $m) { $m = $d2_eps[$k]['video']['date']; } $d2_rows['ai-2days-' . $k] = $m; if ($m > $d2_all) { $d2_all = $m; } }
foreach (array('ai-2days' => $d2_all) + $d2_rows as $su => $m) {
    echo "  <url><loc>{$base}{$su}</loc><lastmod>{$m}</lastmod><changefreq>monthly</changefreq><priority>0.9</priority></url>\n";
}
// 化学物質ページ（2026-12-21）。一覧と1物質1ページ（化管法の物質は政令番号・安衛法だけの物は区分と番号）。lastmod は元の一覧を取り込んだ日
require_once __DIR__ . '/kapp_busshitsu.php';
list($kb_E, $kb_alias) = kb_entities();
echo "  <url><loc>{$base}busshitsu/</loc><lastmod>2026-12-21</lastmod><changefreq>monthly</changefreq><priority>0.7</priority></url>\n";
foreach (array_keys($kb_E) as $kb_id) {
    echo "  <url><loc>{$base}busshitsu/" . htmlspecialchars($kb_id, ENT_QUOTES, 'UTF-8') . "</loc><lastmod>2026-12-21</lastmod><changefreq>monthly</changefreq><priority>0.5</priority></url>\n";
}
echo '</urlset>';

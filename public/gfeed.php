<?php
// Google Merchant Center の商品フィード（2026-12-17）。https://kappstore.exbridge.jp/gfeed.php
// Merchant Center（exbridge@gmail.com で作った kappstore 用）が毎日取りに来る。台帳から毎回作るので、出品・値段の変更はそのまま反映される。
// 載せるのは公開中で、価格があり（開発中・無料の物は載せない）、商品画像があるものだけ。価格は税込（商品ページの構造化データと同じ値）。
// 売っているのはダウンロードのソフトウェア一式なので、送料は0円。
require_once __DIR__ . '/kapp_lib.php';
header('Content-Type: application/xml; charset=utf-8');
$base = 'https://kappstore.exbridge.jp/';
$x = function ($s) { return htmlspecialchars((string)$s, ENT_QUOTES | ENT_XML1, 'UTF-8'); };
echo '<?xml version="1.0" encoding="UTF-8"?>' . "\n";
echo '<rss version="2.0" xmlns:g="http://base.google.com/ns/1.0"><channel>' . "\n";
echo '<title>Kurage App Store</title><link>' . $base . '</link><description>株式会社エクスブリッジの業務システム（オンプレミス・ソースコード付き）</description>' . "\n";
foreach (kapp_apps_published() as $app) {
    if (!empty($app['dev']) || empty($app['image'])) { continue; }
    if (!empty($app['service_url'])) { continue; }   // サービス（保守など）は Google ショッピングに載せない（物・デジタル商品だけ）
    $p = kapp_price_parts($app['price']);
    if ($p['total'] <= 0) { continue; }
    $left = kapp_left_at_price($app);
    $url = $base . 'app.php?id=' . rawurlencode($app['id']);
    $desc = trim(preg_replace('/\s+/u', ' ', (string)(isset($app['summary']) ? $app['summary'] : '')));
    echo '<item>'
       . '<g:id>' . $x($app['id']) . '</g:id>'
       . '<title>' . $x(mb_strimwidth($app['name'], 0, 150, '', 'UTF-8')) . '</title>'
       . '<description>' . $x(mb_strimwidth($desc, 0, 4900, '…', 'UTF-8')) . '</description>'
       . '<link>' . $x($url) . '</link>'
       . '<g:image_link>' . $x($base . 'kapp_media/' . $app['image']) . '</g:image_link>'
       . '<g:availability>' . ($left === 0 ? 'out_of_stock' : 'in_stock') . '</g:availability>'
       . '<g:price>' . $p['total'] . ' JPY</g:price>'
       . '<g:condition>new</g:condition>'
       . '<g:brand>Kurage</g:brand>'
       . '<g:identifier_exists>no</g:identifier_exists>'
       . '<g:google_product_category>313</g:google_product_category>'
       . '<g:product_type>ソフトウェア &gt; 業務システム</g:product_type>'
       . '<g:shipping><g:country>JP</g:country><g:price>0 JPY</g:price></g:shipping>'
       . "</item>\n";
}
echo '</channel></rss>';

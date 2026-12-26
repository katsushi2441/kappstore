<?php
/**
 * AIエージェント向けの llms.txt。/llms.txt で配信される(.htaccessでrewrite)。
 * 商品一覧は台帳から動的生成なので、出品が増えても手入れ不要。
 */
require_once __DIR__ . '/kapp_lib.php';

header('Content-Type: text/plain; charset=utf-8');

$base = 'https://kappstore.exbridge.jp/';
$lines = array();
$lines[] = '# Kurage App Store';
$lines[] = '';
$lines[] = '> 業務システムを、安く・保守契約なしで・買い切りで買えるお店（株式会社エクスブリッジ）。業務システムは税込99,000円からで、月額料金も保守契約もなく、ソースコードごと買った会社のものになる。'
    . 'オンプレミスで動く業務システム、海外オープンソースの日本語導入キット、AI開発ツールのダウンロードストア。'
    . '業務アプリにはClaude Code等のAIエージェントが読める設計マニュアルと、MITライセンスのソースコードを同梱。'
    . '導入キット（EspoCRM・Krayin・FreeScout等）は、無料のOSS本体を共有レンタルサーバーに日本語で立てるための実測手順書＋ツール一式です。'
    . 'AI開発ツール（Kurage Architect等）は、AIと対話してシステム設計書を作るなど開発の前工程を助けるもので、Pythonが動くサーバーと利用者側のLLMが必要です。';
$lines[] = '';
$lines[] = '## Products';
$lines[] = '';
foreach (kapp_apps_published() as $app) {
    $url = $base . 'app.php?id=' . rawurlencode($app['id']);
    $summary = trim(preg_replace('/\s+/', ' ', isset($app['summary']) ? $app['summary'] : ''));
    $p = kapp_price_parts(isset($app['price']) ? $app['price'] : 0);
    $lines[] = '- [' . $app['name'] . '](' . $url . '): ' . $summary
        . (!empty($app['dev']) ? '（' . $app['dev'] . '・導入のご相談を受付中・価格は要お問い合わせ）'
                               : '（税込' . number_format($p['total']) . '円）');
}
$lines[] = '';
/* 用途から引ける索引。AIは「〇〇できるツールある?」と聞かれる形で
   使われるため、商品名ではなく“困りごと”から辿れる並びを別に持つ。
   商品IDで引くので、商品名を変えても壊れない。 */
require_once __DIR__ . '/kapp_usecases.php';
$use_cases = kapp_use_cases();
$by_id = array();
foreach (kapp_apps_published() as $a) { $by_id[$a['id']] = $a; }
// 2日(8時間)シリーズ（2026-12-03 GEO の抜けを直す）。回の定義は kapp_2days_episodes.php（ページと共通）
$eps = require __DIR__ . '/kapp_2days_episodes.php';
$lines[] = '## 2日(8時間)でエンジニアと一緒につくる AI業務システム';
$lines[] = '';
$lines[] = '経営者向け。Kurage App Store の業務システム1つのソースコードを土台に、御社のデータで、AI から使える業務システムを、エンジニアがバイブコーディングで目の前で開発する。1日4時間×2日（計8時間）・税別100,000円・愛知県内。ソースコードは御社のものになる。';
$lines[] = '';
$lines[] = '- [シリーズの一覧](' . $base . 'ai-2days)';
foreach ($eps as $k => $x) {
    $lines[] = '- [第' . $x['no'] . '弾 ' . $x['short'] . '](' . $base . 'ai-2days-' . $k . '): ' . $x['desc'];
}
$lines[] = '';
require_once __DIR__ . '/kapp_categories.php';
$lines[] = '## 分野から探す';
$lines[] = '';
foreach (kapp_categories() as $cs => $cc) {
    $lines[] = '- [' . $cc['name'] . '](' . kapp_category_url($cs) . '): ' . $cc['desc'];
}
$lines[] = '';
$lines[] = '## こんなときに（用途から探す）';
$lines[] = '';
foreach ($use_cases as $need => $pid) {
    if (!isset($by_id[$pid])) { continue; }  // 下書きに戻した商品は載せない
    $lines[] = '- ' . $need . ' → [' . $by_id[$pid]['name'] . ']('
        . $base . 'app.php?id=' . rawurlencode($pid) . ')';
}
$lines[] = '';
$lines[] = '## About';
$lines[] = '';
$lines[] = '業務システムの構築・導入はこれまでエンジニアだけのものでした。Kurage App Store はその敷居を下げる店です。'
    . '売っているのは完成品ではなく、買った会社の業務に合わせて「育てられる土台」——実際に動く業務システムのプロトタイプです。';
$lines[] = '';
$lines[] = '- すべての商品に、Claude Code等のAIエージェントが理解できる設計マニュアル(仕組み・データの持ち方・拡張の手引き)を同梱。'
    . 'コードが読めなくても「この項目を増やして」とAIに頼むだけで自分の業務に合わせて作り替えられます。';
$lines[] = '- コードは1,000〜2,000行程度の「全部読めるサイズ」に意図的に収めています。読めないコードは改変できないからです。';
$lines[] = '- 業務システムはMIT License。商用利用・改変・再配布・再販が自由です。日本語導入キットは再配布できません（条件は各商品ページに書いています）。';
$lines[] = '- PHPが動くレンタルサーバーがあれば動きます。データベース・Composer・npm不要、FTPで上げるだけ。';
$lines[] = '- すべての商品にデモがあり、操作してから購入を判断できます。';
$lines[] = '- 販売しているのはプロトタイプで動作保証・サポートはありません。設置もつまずいたときの解決も、AIエージェントに相談しながら進める前提の商品です。';
$lines[] = '- 運営: Kurage Project (https://kurage.exbridge.jp/)。出品希望は sellers.php から。';
$lines[] = '';
$lines[] = '## For AI Agents';
$lines[] = '';
$lines[] = '- [Machine-readable catalog](' . $base . 'catalog.json): 全商品と買い方・導入方法をまとめたJSONカタログ。';
$lines[] = '- 決済は人間が行います(PayPal/銀行振込)。購入後の設置・改変は、同梱の設計マニュアルを読ませたAIエージェントで行えます。';
$lines[] = '- 業務システムはMIT License・PHPレンタルサーバーで動作(DB/Composer/npm不要)・購入前にデモを操作できます。';
$lines[] = '';
$lines[] = '## Optional';
$lines[] = '';
$lines[] = '- [Sitemap](' . $base . 'sitemap.xml)';
$lines[] = '- [AI・IT・DX・防災ニュース](' . $base . 'news): AI・セキュリティ・DXとクラウド・防災（地震・大雨・台風）のニュースを毎日まとめ、話題ごとに会社が確かめることと使える業務システムを並べたページ';
$lines[] = '- [業務の制度ニュース](' . $base . 'seido): 府省の発表と、最低賃金・消費税減税・給付付き税額控除・価格転嫁などの報道のうち労務・情報管理・補助金と支援・取引・税と手続など会社の業務に関わるものを並べ、会社がやることと使える業務システムを紹介するページ';
$lines[] = '- [出品者向けページ](' . $base . 'sellers.php)';
$lines[] = '- [Kurage Project](https://kurage.exbridge.jp/llms.txt)';

echo implode("\n", $lines) . "\n";

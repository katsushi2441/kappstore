<?php
/**
 * Kurage App Store — 「2日(8時間)でエンジニアと一緒につくる AI業務システム」シリーズ（2026-12-03 ユーザー指示）。
 *
 * 経営者向け。1日4時間×2日（計8時間）・税別10万円・愛知県内。kappstore の当社製品1つのソースコード付きで、
 * バイブコーディングで御社の業務に合わせた AI 対応の業務システムを一緒に作る。AI-IT顧問（月16時間）の手前の入口。
 * 一覧は /<SERIES_SLUG>、各回は /<SERIES_SLUG>-<回の slug>（.htaccess で kapp_2days.php へ。分野ページと同じく平らな形）。
 * 回を増やすときは kapp_2days_episodes.php に足すだけ。題名の先頭は Keyword Planner の実測語（googleads/outputs/kw_2days_*.txt）。
 */
require_once __DIR__ . '/kapp_boot.php';

const KAPP_2D_SLUG = 'ai-2days';
$BASE = 'https://kappstore.exbridge.jp/';
$e = isset($_GET['e']) ? (string)$_GET['e'] : '';
kapp_handle_auth_links(KAPP_2D_SLUG . ($e !== '' ? '-' . $e : ''));

$PRICE_LINE = '1日4時間×2日（計8時間）・100,000円（税別）';
$CONTACT = 'https://exbridge.jp/contact.php';

$EPISODES = require __DIR__ . '/kapp_2days_episodes.php';   // 回の定義（llms.php も読む）

$by = array(); foreach (kapp_apps_published() as $a) { $by[$a['id']] = $a; }

/** 一緒につくる人と、土台のシステム（exbridge.jp/vibeblog/ の右上のプロフィール欄と同じ形・2026-12-03 ユーザー指示） */
function kapp_2d_author($ref, $base = null, $so = false) {   // $base: 土台が当社の製品でない回（OSS のカスタマイズ）は [名前, 下の行]。$so: 設置と設定だけの回（「つくる」と書かない）
    $r = rawurlencode($ref);
    $role = $so ? '担当するエンジニア' : '一緒につくるエンジニア';
    return '<aside class="d2-author" aria-label="' . $role . '"><div class="d2-acards">'
        . '<a class="d2-acard" href="https://x.com/xb_bittensor" target="_blank" rel="noopener"><img src="https://kurage.exbridge.jp/images/bittensorman.webp" width="400" height="400" alt="BittensorMan（小嶋 篤）のアイコン" loading="eager"><span class="d2-arole">' . $role . '</span><b>小嶋 篤</b><span class="d2-asub">BittensorMan ・ @xb_bittensor</span></a>'
        . '<a class="d2-acard" href="https://kappstore.exbridge.jp/#ref=' . $r . '-author"><img class="d2-akg" src="https://kurage.exbridge.jp/images/kurage-mascot-cutout-300.webp" width="300" height="339" alt="Kurage のマスコットキャラクター" loading="eager"><span class="d2-arole">' . ($so ? '導入するもの' : '土台にするシステム') . '</span><b>' . kapp_h($base ? $base[0] : 'Kurage') . '</b><span class="d2-asub">' . kapp_h($base ? $base[1] : 'Kurage App Store') . '</span></a>'
        . '</div><p class="d2-abio">株式会社エクスブリッジ代表取締役。1995年から業務システムを作り、いまは名古屋で、AIを使って中小企業の業務システムを開発しています。当社の業務も、毎日 AI と一緒に回しています。</p>'
        . '<a class="d2-alink" href="https://kurage.exbridge.jp/#ref=' . $r . '-author">プロフィールと開発しているシステム<span>→</span></a>'
        . '<a class="d2-alink" href="https://exbridge.jp/profile.html#ref=' . $r . '-author">運営：株式会社エクスブリッジ（名古屋・2004年設立）<span>→</span></a></aside>';
}

/**
 * 国会議員がフォローする X 公式アカウントの欄（exbridge.jp/vibeblog/・kurage.exbridge.jp と同じ・2026-12-03 ユーザー指示）。
 * 数字は手で書かない。人数と顔は kfollowers/social.json（同じ heteml の exbridge_jp）、フォロワー数は xb_stats_cache.json から毎回読む。
 */
function kapp_2d_social($ref, $so = false) {
    $soc = null;
    foreach (array(dirname(__DIR__) . '/exbridge_jp/kfollowers/social.json', 'https://exbridge.jp/kfollowers/social.json') as $f) {
        $r = @file_get_contents($f, false, stream_context_create(array('http' => array('timeout' => 3))));
        $j = $r ? json_decode($r, true) : null;
        if (is_array($j) && !empty($j['counts'])) { $soc = $j; break; }
    }
    if (!$soc) { return ''; }
    $xc = @json_decode((string)@file_get_contents(dirname(__DIR__) . '/exbridge_jp/xb_stats_cache.json'), true);
    $fol = (int)(is_array($xc) && !empty($xc['x_followers']) ? $xc['x_followers'] : ($soc['account']['followers'] ?? 0));
    $c = $soc['counts']; $n = function ($k) use ($c) { return number_format((int)($c[$k] ?? 0)); };
    $r = rawurlencode($ref);
    $o = '<section class="wrap"><div class="d2-social"><h2>国会議員' . $n('giin') . '人がフォローする X 公式アカウント</h2>'
       . '<p>' . ($so ? '担当するエンジニア' : '一緒につくるエンジニア') . ' BittensorMan の X 公式アカウント <a href="https://x.com/xb_bittensor" target="_blank" rel="noopener">@xb_bittensor</a> は、2010年から運用し、'
       . ($fol > 0 ? 'フォロワー' . number_format($fol) . '人。' : '')
       . '党首・大臣を含む国会議員' . $n('giin') . '人、首長' . $n('shucho') . '人、フォロワー1万人を超えるインフルエンサー' . $n('influencers') . '人、企業' . $n('companies') . '社にフォローされています（' . date('Y年n月') . '時点）。</p>'
       . '<div class="d2-sbox"><a class="d2-sban" href="https://exbridge.jp/kfollowers/#ref=' . $r . '"><img src="https://exbridge.jp/kfollowers/assets/banner.png" width="1500" height="500" alt="@xb_bittensor のフォロワーを紹介する Kurage フォロワーポータル" loading="lazy"></a>';
    if (!empty($soc['giin'])) {
        $o .= '<div class="d2-sbody"><p class="d2-scap">@xb_bittensor をフォローしている国会議員（' . $n('giin') . '人）</p><div class="d2-giin">';
        foreach ($soc['giin'] as $g) {
            $t = kapp_h($g['name'] . '（' . $g['sub'] . '）');
            $o .= '<a href="' . kapp_h($g['url']) . '" rel="nofollow noopener" target="_blank" title="' . $t . '"><img src="' . kapp_h($g['avatar']) . '" alt="' . $t . '" width="34" height="34" loading="lazy" referrerpolicy="no-referrer" onerror="this.parentNode.style.display=\'none\'"></a>';
        }
        $o .= '</div><p class="d2-smore"><a href="https://exbridge.jp/kfollowers/#ref=' . $r . '">Kurage フォロワーポータルで、フォローしてくださっている方々を見る</a></p></div>';
    }
    return $o . '</div></div></section>';
}

function kapp_2d_share($label, $summary, $url, $kind) { return kapp_news_share_box($label, $summary, $url, $kind); }

// ---- 見つからない回 ----
if ($e !== '' && !isset($EPISODES[$e])) {
    http_response_code(404);
    kapp_head('見つかりません | Kurage App Store', 'お探しのページは見つかりませんでした。', $BASE . KAPP_2D_SLUG, true);
    kapp_header('2日(8時間)でエンジニアと一緒につくる AI業務システム', $logged_in, $user, $is_seller, $is_admin);
    echo '<main class="wrap narrow"><p class="empty-note">お探しのページは見つかりませんでした。<br><a href="' . KAPP_2D_SLUG . '">2日(8時間)でエンジニアと一緒につくる AI業務システムへ</a></p></main>';
    kapp_footer();
    exit;
}

$series_name = '2日(8時間)でエンジニアと一緒につくる AI業務システム';
$series_desc = '経営者向けに、Kurage App Store の業務システム1つのソースコードを土台にして、御社の業務に合わせた AI 対応の業務システムを、エンジニアがバイブコーディングで、1日4時間×2日・税別10万円で一緒に開発するサービスです。愛知県内の会社さま向け。';

$css = <<<CSS
<style>
.d2-hero{background:linear-gradient(180deg,#e7f3f2,#f5fbfb);border:1px solid var(--panel-line);border-radius:22px;padding:26px 24px;margin:14px 0 22px;box-shadow:var(--shadow)}
.d2-ha{display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:22px;align-items:start}
.d2-author{background:#fff;border:1px solid #dfe8ec;border-radius:12px;padding:12px}
.d2-acards{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.d2-acard{display:flex;flex-direction:column;align-items:center;text-align:center;text-decoration:none;color:#17242b;padding:8px 4px;border-radius:10px;background:#f6f9fa}
.d2-acard:hover{text-decoration:none}
.d2-acard img{display:block;width:72px;height:72px;object-fit:cover;border-radius:10px;border:1px solid #dfe8ec;background:#fff}
.d2-acard img.d2-akg{object-fit:contain;padding:4px;box-sizing:border-box}
.d2-arole{margin-top:6px;font-size:10.5px;letter-spacing:0;white-space:nowrap;color:#5f7078;line-height:1.5}
.d2-acard b{font-size:14px;margin-top:2px;line-height:1.5}
.d2-asub{font-size:11.5px;color:#0b6fa8;line-height:1.5}
.d2-abio{font-size:13px;line-height:1.75;color:#3a4a52;margin:10px 2px}
.d2-alink{display:flex;justify-content:space-between;gap:8px;padding:8px 10px;margin-top:6px;border:1px solid #17242b;border-radius:8px;color:#17242b;text-decoration:none;font-size:13px;font-weight:700;line-height:1.5}
.d2-alink:hover{text-decoration:none;background:#f6f9fa}
.d2-alink span{color:#e0831a}
@media(max-width:900px){.d2-ha{display:block}.d2-author{margin-top:18px}}
.d2-social{margin:8px 0 0;padding:16px 18px;background:#f4f8fd;border:1px solid #dbe6f3;border-radius:12px}
.d2-social h2{font-size:18px;margin:0 0 6px;line-height:1.5}
.d2-social>p{font-size:14px;line-height:1.8;margin:0 0 12px}
.d2-sbox{display:flex;gap:14px;align-items:center}
.d2-sban{flex:0 0 330px}
.d2-sban img{display:block;width:100%;height:auto;border-radius:8px}
.d2-scap{margin:0 0 6px;font-size:13.5px;font-weight:700}
.d2-giin{display:flex;flex-wrap:wrap;gap:4px}
.d2-giin img{display:block;width:34px;height:34px;border-radius:50%;object-fit:cover;border:1px solid #cfdbe8;background:#fff}
.d2-smore{margin:8px 0 0;font-size:13px}
@media(max-width:900px){.d2-sbox{display:block}.d2-sban{display:block;margin:0 0 10px}}
.d2-kicker{display:inline-block;font-size:12.5px;font-weight:700;color:#fff;background:var(--teal-deep);border-radius:99px;padding:3px 12px;margin-bottom:10px}
.d2-hero h1{font-size:clamp(22px,4.2vw,32px);line-height:1.45;margin:0 0 10px;overflow-wrap:anywhere}
.d2-hero .lead{font-size:15.5px;line-height:1.9;margin:0 0 16px;overflow-wrap:anywhere}
.d2-price{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 16px}
.d2-price div{background:#fff;border:1px solid var(--gold-line);border-radius:14px;padding:10px 16px;min-width:150px;flex:1 1 150px}
.d2-price b{display:block;font-size:20px;font-family:"Zen Maru Gothic",sans-serif;color:var(--abyss)}
.d2-price small{font-size:12px;color:var(--abyss-soft)}
.d2-cta{display:flex;flex-wrap:wrap;gap:10px}
.d2-cta a{display:inline-flex;align-items:center;justify-content:center;min-height:46px;padding:10px 22px;border-radius:99px;font-weight:800;font-size:15px;text-decoration:none}
.d2-cta .main{background:var(--teal-deep);color:#fff}
.d2-cta .sub{background:#fff;color:var(--teal-deep);border:1.5px solid var(--teal)}
.d2-sec{margin:0 0 30px}
.d2-sec h2{font-size:20px;margin:0 0 12px;padding-left:12px;border-left:5px solid var(--teal)}
.d2-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px}
.d2-card{background:#fff;border:1px solid var(--panel-line);border-radius:16px;padding:16px 18px}
.d2-card h3{font-size:16px;margin:0 0 6px;line-height:1.5}
.d2-card p{font-size:14px;line-height:1.8;margin:0;color:#33414d}
.d2-card .n{display:inline-flex;align-items:center;justify-content:center;width:26px;height:26px;border-radius:50%;background:var(--teal);color:#fff;font-size:13px;font-weight:800;margin-right:6px}
.d2-days{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:12px}
.d2-day{background:#fff;border:1px solid var(--panel-line);border-top:5px solid var(--teal);border-radius:16px;padding:16px 18px}
.d2-day .t{font-size:12.5px;font-weight:800;color:var(--teal-deep)}
.d2-day h3{font-size:17px;margin:2px 0 6px}
.d2-day p{font-size:14px;line-height:1.85;margin:0}
.d2-need{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px}
.d2-need .d2-card{background:var(--gold-bg);border-color:var(--gold-line)}
.d2-tbl{width:100%;border-collapse:collapse;background:#fff;border:1px solid var(--panel-line);border-radius:14px;overflow:hidden;font-size:14px}
.d2-tbl th,.d2-tbl td{padding:10px 14px;border-bottom:1px solid var(--panel-line);text-align:left;vertical-align:top;line-height:1.75}
.d2-tbl th{width:34%;background:var(--panel);font-weight:700}
.d2-faq details{background:#fff;border:1px solid var(--panel-line);border-radius:14px;padding:12px 16px;margin:0 0 8px}
.d2-faq summary{font-weight:700;cursor:pointer;line-height:1.6}
.d2-faq p{margin:8px 0 0;font-size:14px;line-height:1.85}
.d2-ep{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:14px}
.d2-ep a.d2-card{display:block;color:inherit;text-decoration:none}
.d2-ep a.d2-card:hover{border-color:var(--teal);box-shadow:var(--shadow)}
.d2-ep img{width:100%;height:auto;object-fit:contain;border-radius:10px;margin:0 0 10px;background:#fff}
.d2-video video{width:100%;border-radius:16px;border:1.5px solid var(--panel-line);display:block;background:#000}
.d2-video video.portrait{max-width:360px;margin:0 auto}
.d2-shots{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,380px),1fr));gap:14px}
.d2-shot{background:#fff;border:1px solid var(--panel-line);border-radius:16px;padding:12px;margin:0}
.d2-shot img{width:100%;height:auto;object-fit:contain;border-radius:10px;border:1px solid var(--panel-line);display:block}
.d2-shot figcaption{font-size:13.5px;line-height:1.75;margin-top:8px}
.d2-shot figcaption b{display:block;font-size:15px}
.d2-vibe{font-size:14px;line-height:1.8;margin:-6px 0 16px;padding:8px 12px;background:#fff;border:1px dashed var(--teal);border-radius:10px;overflow-wrap:anywhere}
.d2-cmp{display:grid;grid-template-columns:1fr auto 1fr;gap:12px;align-items:stretch}
.d2-cmp>div{border-radius:16px;padding:16px 18px;display:flex;flex-direction:column;justify-content:center;min-width:0}
.d2-cmp small{display:block;font-size:12.5px;line-height:1.7}
.d2-cmp b{display:block;font-size:clamp(22px,5vw,32px);line-height:1.3;margin:2px 0}
.d2-cmp b span{font-size:13px;font-weight:700}
.d2-cmp-a{background:var(--panel);border:1px solid var(--panel-line);color:var(--abyss-soft)}
.d2-cmp-a b{text-decoration:line-through;text-decoration-thickness:2px}
.d2-cmp-b{background:#fff;border:2px solid var(--teal)}
.d2-cmp-b b{color:var(--teal-deep)}
.d2-cmp-x{font-size:26px;font-weight:800;color:var(--teal-deep);padding:0 !important}
@media(max-width:520px){.d2-cmp{grid-template-columns:1fr}.d2-cmp-x{transform:rotate(90deg);align-items:center}}
.d2-note{font-size:13px;color:var(--abyss-soft);line-height:1.8}
@media(max-width:520px){.d2-hero{padding:20px 16px}.d2-tbl th{width:38%}.d2-tbl th,.d2-tbl td{padding:9px 10px}}
</style>
CSS;

$ld_org = array('@type' => 'Organization', 'name' => '株式会社エクスブリッジ', 'url' => 'https://exbridge.jp/',
    'address' => array('@type' => 'PostalAddress', 'addressRegion' => '愛知県', 'addressLocality' => '名古屋市瑞穂区', 'streetAddress' => '内浜町34-9 305'));

// 請求・支払い・契約の時期（2026-12-04 ユーザー指定：1日目に請求書、2日目の前日までに支払いと契約。1日目は当社の AI と環境で開発し、2日目が導入）
$TIMING_FAQ = array(
    array('請求と支払いはいつですか？', '1日目に請求書をお渡しします。お支払いは、2日目の前日までにお願いします。'),
    array('サーバーや AI の契約は、いつまでに要りますか？', '2日目の前日までで間に合います。1日目は当社の AI と当社の環境で開発するので、御社のサーバーや Claude Code などの AI の契約は、1日目にはまだ要りません。2日目に御社の置き場所へ導入し、御社の AI からつなぎます。'),
);
// 従来の開発費との比較（2026-12-04 ユーザー指定：従来100万〜300万円 → バイブコーディングで 1/10〜1/30）
$COST_FAQ = array('なぜ10万円でできるのですか？', 'これまで100万〜300万円ほどかかっていた規模の業務システムです。すでに動いている製品のソースコードを土台にして、エンジニアが AI に指示を出して開発するバイブコーディングで進めるので、開発にかかる時間が大きく減り、費用は 1/10〜1/30 になりました。');
// 設置と設定だけの回（setup_only）の時期。1日目から御社のサーバーに設置し、AI は使わない（2026-12-28 PMDA の照会）
$TIMING_FAQ_SO = array(
    $TIMING_FAQ[0],
    array('サーバーはいつまでに要りますか？ AI の契約は要りますか？', 'サーバーは1日目までにご用意ください。1日目から、御社のサーバーに設置するためです。AI の契約は要りません。この導入では AI を使わず、エンジニアが同梱の手順書どおりに設置と設定を進めます。プログラムを作ることも、変えることもありません。'),
);
function kapp_2d_cost() {
    return '<div class="d2-cmp">'
        . '<div class="d2-cmp-a"><small>これまでの業務システムの開発</small><b>100万〜300万円</b><small>仕様書を固めてから、数か月かけて作る</small></div>'
        . '<div class="d2-cmp-x" aria-hidden="true">→</div>'
        . '<div class="d2-cmp-b"><small>AI 時代のバイブコーディング</small><b>10万円<span>（税別）</span></b><small>2日（8時間）・費用は 1/10〜1/30</small></div>'
        . '</div>'
        . '<p style="font-size:14.5px;line-height:1.9;margin:12px 0 0">これまで100万〜300万円ほどかかっていた規模の業務システムが、2日（8時間）・10万円で開発できるようになりました。すでに動いている製品のソースコードを土台にして、エンジニアが AI に指示を出しながら開発するので、開発にかかる時間が大きく減ったためです。</p>';
}
function kapp_2d_timing($so = false) {
    if ($so) {
        return '<div class="d2-days">'
            . '<div class="d2-day"><span class="t">1日目まで</span><h3>データとサーバーのご用意</h3><p>試しに開く画像と、置き場所にするサーバーを、1日目までにご用意ください。AI のご契約は要りません。</p></div>'
            . '<div class="d2-day"><span class="t">1日目</span><h3>御社のサーバーに設置する</h3><p>同梱の手順書どおりに、御社のサーバーへ設置して起動します。この日に請求書をお渡しします。</p></div>'
            . '<div class="d2-day"><span class="t">2日目の前日まで</span><h3>お支払い</h3><p>料金のお支払いを、この日までにお願いします。</p></div>'
            . '<div class="d2-day"><span class="t">2日目</span><h3>設定を整えて、使い方をお伝えする</h3><p>1日目に設置したものの設定を整え、使い方をお伝えします。</p></div>'
            . '</div>';
    }
    return '<div class="d2-days">'
        . '<div class="d2-day"><span class="t">1日目</span><h3>当社の AI と環境で開発する</h3><p>御社のサーバーや AI のご契約は、この日にはまだ要りません。データだけお持ちください。この日に請求書をお渡しします。</p></div>'
        . '<div class="d2-day"><span class="t">2日目の前日まで</span><h3>お支払いと、サーバー・AI のご契約</h3><p>料金のお支払いと、置き場所にするサーバー、Claude Code など AI の有料プランのご契約を、この日までにお願いします。どれを選ぶかは、1日目に一緒に決めます。</p></div>'
        . '<div class="d2-day"><span class="t">2日目</span><h3>御社の置き場所に導入する</h3><p>1日目に作ったものを御社のサーバーに入れ、御社の AI からつないで、使い方と直し方をお伝えします。</p></div>'
        . '</div>';
}

if ($e === '') {
    // ---- シリーズの一覧 ----
    $title = 'AI業務システムを2日で作る｜100万〜300万の開発が10万円';   // 検索結果の題名は32字まで（2026-12-03）
    $series_seo_desc = '経営者向け。100万〜300万円かかっていた規模の業務システムを、エンジニアとバイブコーディングで2日（計8時間）・税別10万円で開発。ソースコード付き・愛知県内。主なシステムはBIツール・受発注・AI-OCR・LINE CRM・営業支援（SFA）・商圏GISなど全' . count($EPISODES) . '種類。';
    $canonical = $BASE . KAPP_2D_SLUG;
    // 一覧のページの FAQ（2026-12-03 ユーザー「1,2やって」：AEO のため。答えはこのページの本文にある事実だけ）
    $hub_faq = array(
        array('2日で何ができますか？', '回ごとに土台にする業務システムが決まっていて、そのソースコードを土台に、御社の業務とデータに合わせて AI から使える業務システムにします。1日4時間×2日（計8時間）で、エンジニアがバイブコーディングで目の前で開発します。'),
        array('料金はいくらですか？何が含まれますか？', '100,000円（税別）です。1日4時間×2日（計8時間）の開発と、土台にする製品1つのソースコードが含まれます。作ったものは、ソースコードごと御社に残ります。'),
        array('何を作れますか？', 'いま作れるのは ' . implode('、', array_map(function ($x) { return $x['short']; }, array_values($EPISODES))) . ' の' . count($EPISODES) . '種類です。回ごとに作るものが決まっているので、「自社の何に AI を使えばいいか」から考える必要はありません。'),
        array('どこで受けられますか？', '愛知県内が対象です。名古屋市外は Zoom を中心に進めます。'),
        array('作ったシステムはどこに置きますか？', 'ホームページのレンタルサーバー、いまお使いのサーバー、新しく用意する Linux のマシンのどれかに入れます。ソースコードごと御社のものです。'),
        array('バイブコーディングとは何ですか？', 'AI に指示を出しながら、動く画面を一緒に見て、その場で直していく開発のしかたです。持ち帰って作らないので、どう作ったかが全部見えます。'),
        array('2日で作ったあとも頼めますか？', 'ほかの業務もシステムにしたい、毎月相談したいという場合は、AI-IT顧問（月16時間・税別16万円）をご用意しています。'),
    );
    array_splice($hub_faq, 2, 0, array_merge(array($COST_FAQ), $TIMING_FAQ));
    $ld = array(
        array('@context' => 'https://schema.org', '@type' => 'BreadcrumbList', 'itemListElement' => array(
            array('@type' => 'ListItem', 'position' => 1, 'name' => 'Kurage App Store', 'item' => $BASE),
            array('@type' => 'ListItem', 'position' => 2, 'name' => $series_name, 'item' => $canonical))),
        array('@context' => 'https://schema.org', '@type' => 'FAQPage', 'mainEntity' => array_map(function ($qa) {
            return array('@type' => 'Question', 'name' => $qa[0], 'acceptedAnswer' => array('@type' => 'Answer', 'text' => $qa[1]));
        }, $hub_faq)),
        array('@context' => 'https://schema.org', '@type' => 'CollectionPage', 'name' => $title, 'url' => $canonical, 'description' => $series_desc, 'inLanguage' => 'ja', 'publisher' => $ld_org),
        array('@context' => 'https://schema.org', '@type' => 'ItemList', 'name' => $series_name, 'numberOfItems' => count($EPISODES),
              'itemListElement' => array_values(array_map(function ($k, $x) use ($BASE) { return array('@type' => 'ListItem', 'position' => $x['no'], 'name' => $x['title'], 'url' => $BASE . KAPP_2D_SLUG . '-' . $k); }, array_keys($EPISODES), $EPISODES))),
    );
    // OGP は scripts/make_2days_ogp.py で作る。作り直したら URL も変わるように（X は同じ URL のカードを覚えて古いまま出す）
    kapp_head($title, $series_seo_desc, $canonical, false, json_encode($ld, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES), $BASE . 'assets/og/ai-2days.png?v=' . (int)@filemtime(__DIR__ . '/assets/og/ai-2days.png'));
    kapp_header($series_name, $logged_in, $user, $is_seller, $is_admin);
    echo $css;
    ?>
<main class="wrap">
  <p style="font-size:12.5px;margin-top:12px"><a href="index.php">Kurage App Store</a> › <?php echo kapp_h($series_name); ?></p>
  <section class="d2-hero d2-ha"><div class="d2-hm">
    <span class="d2-kicker">経営者向け・愛知県内</span>
    <h1><a href="<?php echo KAPP_2D_SLUG; ?>" style="color:inherit">2日(8時間)でエンジニアと一緒につくる AI業務システム</a></h1>
    <?php echo kapp_2d_share('Kurage App Store｜' . $series_name, $series_desc, $canonical, KAPP_2D_SLUG); ?>
    <p class="lead">顧問契約をいきなり結ぶのは重い。それなら、まず2日だけ一緒に作ってみませんか。Kurage App Store の業務システム1つのソースコードを土台に、御社の業務とデータに合わせて、AI から使える業務システムを、バイブコーディングで目の前で開発します。作ったものは、ソースコードごと御社に残ります。</p>
    <div class="d2-price">
      <div><small>時間</small><b>1日4時間×2日</b><small>計8時間</small></div>
      <div><small>料金</small><b>100,000円</b><small>税別・製品1つのソースコード付き</small></div>
      <div><small>対象</small><b>愛知県内</b><small>名古屋市外は Zoom を中心に</small></div>
    </div>
    <div class="d2-cta"><a class="main" href="<?php echo kapp_h($CONTACT . '#ref=kapp-' . KAPP_2D_SLUG); ?>">相談する</a></div>
    </div>
    <?php echo kapp_2d_author('kapp-' . KAPP_2D_SLUG); ?>
  </section>

  <section class="d2-sec">
    <h2>100万〜300万円かかっていた開発が、2日・10万円に</h2>
    <?php echo kapp_2d_cost(); ?>
  </section>

  <section class="d2-sec d2-video">
    <h2>紹介動画（約40秒）</h2>
    <video src="https://kurage.exbridge.jp/pv/ai-2days-pv-40s.mp4" controls playsinline preload="metadata" poster="https://kurage.exbridge.jp/pv/ai-2days-pv-poster.jpg"></video>
    <p class="d2-note" style="margin-top:8px">始めた理由といまある4つの回は、<a href="https://exbridge.jp/vibeblog/2026-12-03-ai-gyomu-system-2days.html#ref=kapp-ai-2days">紹介の記事</a>に書きました。</p>
  </section>

  <section class="d2-sec">
    <h2>いま作れるもの</h2>
    <div class="d2-ep">
    <?php foreach ($EPISODES as $k => $x): $app = isset($by[$x['app']]) ? $by[$x['app']] : null; ?>
      <a class="d2-card" href="<?php echo kapp_h(KAPP_2D_SLUG . '-' . $k); ?>">
        <?php if ($app && !empty($app['image'])): ?><img src="<?php echo kapp_h('kapp_media/' . $app['image']); ?>" alt="<?php echo kapp_h($x['product']); ?>" loading="lazy"><?php endif; ?>
        <span class="d2-kicker" style="margin-bottom:6px"><?php echo !empty($x['setup_only']) ? '設置と設定だけ（開発は行いません）' : '第' . (int)$x['no'] . '弾'; ?>・<?php echo kapp_h($x['short']); ?></span>
        <h3><?php echo kapp_h($x['h1']); ?></h3>
        <p><?php echo kapp_h(isset($x['src_line']) ? $x['src_line'] : $x['product'] . ' のソースコード付き'); ?></p>
      </a>
    <?php endforeach; ?>
    </div>
  </section>

  <section class="d2-sec">
    <h2>どう進めるか</h2>
    <div class="d2-cards">
      <div class="d2-card"><h3><span class="n">1</span>作るものは最初から決まっている</h3><p>回ごとに、土台にする業務システムが決まっています。「自社の何に AI を使えばいいか」から考える必要はありません。</p></div>
      <div class="d2-card"><h3><span class="n">2</span>バイブコーディングで、目の前で開発する</h3><p>AI に指示を出しながら、動く画面を一緒に見て、その場で直していく開発のしかた（バイブコーディング）です。持ち帰って作らないので、どう作ったかが全部見えます。</p></div>
      <div class="d2-card"><h3><span class="n">3</span>御社の置き場所に残る</h3><p>ホームページのレンタルサーバー、いまお使いのサーバー、新しく用意する Linux のマシンのどれかに入れます。ソースコードごと御社のものです。</p></div>
    </div>
  </section>

  <section class="d2-sec">
    <h2>お支払いとご準備の時期</h2>
    <p style="font-size:14.5px;line-height:1.9;margin:0 0 12px">1日目は当社の AI と環境で開発し、2日目に御社へ導入します。お支払いも、サーバーや AI のご契約も、1日目に動くものを見てからで間に合います。</p>
    <?php echo kapp_2d_timing(); ?>
  </section>

  <section class="d2-sec">
    <h2>続けて頼みたいときは</h2>
    <p style="font-size:14.5px;line-height:1.9">2日で作ったあと、ほかの業務もシステムにしたい、毎月相談したいという場合は、<a href="https://exbridge.jp/ai-it-komon.html#ref=kapp-<?php echo KAPP_2D_SLUG; ?>">AI-IT顧問（月16時間・税別16万円）</a>をご用意しています。</p>
  </section>

  <section class="d2-sec d2-faq">
    <h2>よくある質問</h2>
    <?php foreach ($hub_faq as $qa): ?>
      <details><summary><?php echo kapp_h($qa[0]); ?></summary><p><?php echo kapp_h($qa[1]); ?></p></details>
    <?php endforeach; ?>
  </section>
</main>
    <?php
    echo kapp_2d_social('kapp-' . KAPP_2D_SLUG);
    kapp_footer();
    exit;
}

// ---- 各回のページ ----
// OSS をカスタマイズする回（第51弾 leantime から・2026-12-06）は、当社製品の MIT のソースではないので、src_line（「◯◯のソースコード付き」の代わり）と includes（料金表の「含むもの」）を回の定義で上書きする
$x = $EPISODES[$e];
$app = isset($by[$x['app']]) ? $by[$x['app']] : null;
$canonical = $BASE . KAPP_2D_SLUG . '-' . $e;
$kind = KAPP_2D_SLUG . '-' . $e;
$title = isset($x['seo_title']) ? $x['seo_title'] : $x['title'] . '｜Kurage App Store';   // 検索結果の題名は32字まで（2026-12-03）
// 設置と設定だけを行う回（setup_only。OHIF の導入・2026-12-25）は、開発・改修の案内を出さない
$SO = !empty($x['setup_only']);
// 設置と設定だけの回では、ページの上部に開発のシリーズの名前を出さない（開発を行う回と読めるため。2026-12-28 PMDA の5回目の照会）
$series_label = $SO ? '2日(8時間)の導入のサービス' : $series_name;
$faq = $SO ? array_merge($x['faq'], array(
    array('どこに置けますか？', isset($x['faq_place']) ? $x['faq_place'] : ''),
    array('料金に含まれないものは何ですか？', 'サーバーの費用と、8時間を超える作業です。8時間を超える分は、事前にお見積りします。'),
    $TIMING_FAQ_SO[0],
    $TIMING_FAQ_SO[1],
    array('どの地域で受けていますか？', '愛知県内の会社さま向けです。名古屋市外は Zoom を中心に対応します。'),
)) : array_merge($x['faq'], array(
    array('バイブコーディングで開発するとは、どういうことですか？', 'AI に指示を出してプログラムを書かせ、動く画面を見ながらその場で直していく開発のしかたです。このシリーズでは、エンジニアが御社と一緒に画面を見ながら AI に指示を出すので、仕様書を先に固めなくても、御社の業務に合った形にその場で近づけられます。どう指示してどう作ったかも、全部見ていただけます。'),
    array('2日で、本当にできるのですか？', '土台になる ' . $x['product'] . ' はすでに動く製品なので、2日間は御社のデータと業務に合わせることに使えます。2日で手に入るものは、このページの「2日で手に入るもの」のとおりです。'),
    array('どこに置けますか？', isset($x['faq_place']) ? $x['faq_place'] : '御社のホームページのレンタルサーバー（PHP 8.3 が使えるもの）、いまお使いのサーバー、新しく用意する Linux のマシンのどれかです。サーバーを持っていない場合は、ご相談のときに置き場所から決めます。'),
    array('料金に含まれないものは何ですか？', 'サーバーの費用、AI の利用料（Claude などの有料プラン）、8時間を超える作業です。8時間を超える分は、事前にお見積りします。'),
    $COST_FAQ,
    $TIMING_FAQ[0],
    $TIMING_FAQ[1],
    array('どの地域で受けていますか？', '愛知県内の会社さま向けです。名古屋市外は Zoom を中心に対応します。'),
));
$ld = array(
    array('@context' => 'https://schema.org', '@type' => 'Service', 'name' => $x['title'], 'serviceType' => $x['short'], 'description' => $x['desc'], 'url' => $canonical,
          'provider' => $ld_org, 'areaServed' => array('@type' => 'AdministrativeArea', 'name' => '愛知県'),
          'offers' => array('@type' => 'Offer', 'price' => '100000', 'priceCurrency' => 'JPY', 'description' => '税別。' . $PRICE_LINE . '。' . (isset($x['src_line']) ? $x['src_line'] : $x['product'] . ' のソースコード一式付き'))),
    array('@context' => 'https://schema.org', '@type' => 'BreadcrumbList', 'itemListElement' => array(
        array('@type' => 'ListItem', 'position' => 1, 'name' => 'Kurage App Store', 'item' => $BASE),
        array('@type' => 'ListItem', 'position' => 2, 'name' => $series_label, 'item' => $BASE . KAPP_2D_SLUG),
        array('@type' => 'ListItem', 'position' => 3, 'name' => $x['short'], 'item' => $canonical))),
    array('@context' => 'https://schema.org', '@type' => 'FAQPage', 'mainEntity' => array_map(function ($qa) {
        return array('@type' => 'Question', 'name' => $qa[0], 'acceptedAnswer' => array('@type' => 'Answer', 'text' => $qa[1]));
    }, $faq)),
);
// 紹介動画（PV）があれば VideoObject（動画検索に出す・2026-12-06）。日付は kpv 台帳の登録日
if (!empty($x['video']['date'])) {
    $ld[] = array('@context' => 'https://schema.org', '@type' => 'VideoObject', 'name' => $x['video']['label'], 'description' => isset($x['seo_desc']) ? $x['seo_desc'] : $x['desc'],
        'thumbnailUrl' => $x['video']['poster'], 'contentUrl' => $x['video']['src'], 'uploadDate' => $x['video']['date'] . 'T09:00:00+09:00',
        'duration' => 'PT' . (int)(isset($x['video']['secs']) ? $x['video']['secs'] : 40) . 'S', 'inLanguage' => 'ja', 'publisher' => $ld_org);
}
kapp_head($title, isset($x['seo_desc']) ? $x['seo_desc'] : $x['desc'], $canonical, false, json_encode($ld, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES), $app && !empty($app['image']) ? $BASE . 'kapp_media/' . $app['image'] : '');
kapp_header($series_label, $logged_in, $user, $is_seller, $is_admin);
echo $css;
$demo = $app && !empty($app['demo_url']) && empty($x['no_demo']) ? $app['demo_url'] : '';   // no_demo: 公開デモに誰でも入れない製品（合言葉を出していない）
?>
<main class="wrap">
  <p style="font-size:12.5px;margin-top:12px"><a href="index.php">Kurage App Store</a> › <?php if ($SO): ?><?php echo kapp_h($series_label); ?><?php else: ?><a href="<?php echo KAPP_2D_SLUG; ?>"><?php echo kapp_h($series_name); ?></a><?php endif; ?> › <?php echo kapp_h($x['short']); ?></p>
  <section class="d2-hero d2-ha"><div class="d2-hm">
    <span class="d2-kicker"><?php echo $SO ? kapp_h($series_label) . '（設置と設定だけ。開発は行いません）' : kapp_h($series_name) . '・第' . (int)$x['no'] . '弾'; ?></span>
    <h1><a href="<?php echo kapp_h($kind); ?>" style="color:inherit"><?php echo kapp_h($x['h1']); ?></a></h1>
    <?php echo kapp_2d_share('Kurage App Store｜' . $x['short'] . 'を2日で', $x['desc'], $canonical, $kind); ?>
    <p class="lead"><?php echo kapp_h($x['lead']); ?></p>
    <?php if ($SO): ?>
    <p class="d2-vibe">2日間は、エンジニアが同梱の手順書どおりに<b>設置と設定</b>を進めます。<?php echo kapp_h($x['product']); ?> の機能は変えません。画面を御社と一緒に見ながら、使い方をお伝えします。</p>
    <?php else: ?>
    <p class="d2-vibe">2日間は、エンジニアが<b>バイブコーディング</b>で開発します。<?php echo kapp_h($x['product']); ?> を土台に、AI に指示を出しながら、動く画面を御社と一緒に見て、その場で直していきます。</p>
    <?php endif; ?>
    <div class="d2-price">
      <div><small>時間</small><b>1日4時間×2日</b><small>計8時間</small></div>
      <div><small>料金</small><b>100,000円</b><small>税別・<?php echo kapp_h(isset($x['src_line']) ? $x['src_line'] : $x['product'] . ' のソースコード付き'); ?></small></div>
      <div><small>対象</small><b>愛知県内</b><small>名古屋市外は Zoom を中心に</small></div>
    </div>
    <div class="d2-cta">
      <a class="main" href="<?php echo kapp_h($CONTACT . '#ref=kapp-' . $kind); ?>">相談する</a>
      <?php if ($demo !== ''): ?><a class="sub" href="<?php echo kapp_h($demo . '#ref=kapp-' . $kind); ?>">デモを触る</a><?php endif; ?>
      <a class="sub" href="<?php echo kapp_h('app.php?id=' . $x['app'] . '#ref=kapp-' . $kind); ?>"><?php echo kapp_h($x['product']); ?> の製品ページ</a>
    </div>
    </div>
    <?php echo kapp_2d_author('kapp-' . $kind, isset($x['base_card']) ? $x['base_card'] : null, $SO); ?>
  </section>

  <?php if (!empty($x['video'])): ?>
  <section class="d2-sec d2-video">
    <h2><?php echo kapp_h($x['video']['label']); ?></h2>
    <video<?php echo !empty($x['video']['portrait']) ? ' class="portrait"' : ''; ?> src="<?php echo kapp_h($x['video']['src']); ?>" controls playsinline preload="metadata" poster="<?php echo kapp_h($x['video']['poster']); ?>"></video>
  </section>
  <?php endif; ?>

  <section class="d2-sec">
    <h2>こんなことで困っていませんか</h2>
    <div class="d2-cards">
    <?php foreach ($x['pains'] as $p): ?>
      <div class="d2-card"><h3><?php echo kapp_h($p[0]); ?></h3><p><?php echo kapp_h($p[1]); ?></p></div>
    <?php endforeach; ?>
    </div>
  </section>

  <section class="d2-sec">
    <h2>2日で手に入るもの</h2>
    <div class="d2-cards">
    <?php foreach ($x['gets'] as $i => $g): ?>
      <div class="d2-card"><h3><span class="n"><?php echo $i + 1; ?></span><?php echo kapp_h($g[0]); ?></h3><p><?php echo kapp_h($g[1]); ?></p></div>
    <?php endforeach; ?>
    </div>
  </section>

  <?php if (!empty($x['shots'])): ?>
  <section class="d2-sec">
    <h2><?php echo kapp_h($x['product']); ?> のデモの画面</h2>
    <p class="d2-note" style="margin:0 0 10px"><?php echo kapp_h(isset($x['shots_note']) ? $x['shots_note'] : ''); ?><?php if ($demo !== ''): ?><a href="<?php echo kapp_h($demo . '#ref=kapp-' . $kind . '-shots'); ?>">デモは実際に触れます</a>。<?php endif; ?></p>
    <div class="d2-shots">
    <?php foreach ($x['shots'] as $sh): ?>
      <figure class="d2-shot"><a href="<?php echo kapp_h($sh[0]); ?>" target="_blank" rel="noopener"><img src="<?php echo kapp_h($sh[0]); ?>" alt="<?php echo kapp_h($x['product'] . 'の' . $sh[1] . '。' . $sh[2]); ?>" width="1366" height="900" loading="lazy"></a><figcaption><b><?php echo kapp_h($sh[1]); ?></b><?php echo kapp_h($sh[2]); ?></figcaption></figure>
    <?php endforeach; ?>
    </div>
  </section>
  <?php endif; ?>

  <?php if (!$SO): ?>
  <section class="d2-sec">
    <h2>100万〜300万円かかっていた開発が、2日・10万円に</h2>
    <?php echo kapp_2d_cost(); ?>
  </section>
  <?php endif; ?>

  <section class="d2-sec">
    <h2>2日間の進め方</h2>
    <?php if ($SO): ?>
    <p style="font-size:14.5px;line-height:1.9;margin:0 0 12px">同梱の手順書に沿って、設置・起動・設定を順に進めます。開発や機能の変更は行いません。</p>
    <?php else: ?>
    <p style="font-size:14.5px;line-height:1.9;margin:0 0 12px">仕様書を先に固めるのではなく、バイブコーディングで開発します。AI に作らせた画面を御社のデータで動かし、「ここはこうしたい」をその場で AI に直させる、をくり返します。</p>
    <?php endif; ?>
    <div class="d2-days">
    <?php foreach ($x['days'] as $d): ?>
      <div class="d2-day"><span class="t"><?php echo kapp_h($d[0]); ?></span><h3><?php echo kapp_h($d[1]); ?></h3><p><?php echo kapp_h($d[2]); ?></p></div>
    <?php endforeach; ?>
    </div>
    <p class="d2-note" style="margin-top:8px">2日は続けてでなくても構いません。1か月の中で、ご都合のよい日に合わせます。</p>
  </section>

  <section class="d2-sec">
    <h2>用意していただくもの</h2>
    <div class="d2-need">
      <div class="d2-card"><h3>データ</h3><p><?php echo kapp_h($x['need_data']); ?></p></div>
      <div class="d2-card"><h3>置き場所</h3><p><?php echo kapp_h(isset($x['need_place']) ? $x['need_place'] : 'ホームページのレンタルサーバー（PHP 8.3）、いまお使いのサーバー、新しく用意する Linux のマシンのどれか。'); ?></p></div>
      <?php if (!$SO): ?><div class="d2-card"><h3>AI のアカウント</h3><p>Claude など、MCP に対応した AI の有料プラン。御社のアカウントでつなぐので、使い方が社内に残ります。</p></div><?php endif; ?>
    </div>
    <?php if ($SO): ?>
    <p class="d2-note" style="margin-top:8px">データと置き場所（サーバー）は、1日目までにご用意ください。AI のご契約は要りません。</p>
    <?php if (!empty($x['need_note'])): ?><p class="d2-note" style="margin-top:8px"><?php echo kapp_h($x['need_note']); ?></p><?php endif; ?>
    <?php else: ?>
    <p class="d2-note" style="margin-top:8px">データは1日目にお持ちください。置き場所（サーバー）と AI のアカウントのご契約は、2日目の前日までで間に合います。1日目は当社の AI と環境で開発するためです。</p>
    <?php endif; ?>
  </section>

  <section class="d2-sec">
    <h2>料金</h2>
    <table class="d2-tbl">
      <tr><th>料金</th><td>100,000円（税別）</td></tr>
      <tr><th>時間</th><td>1日4時間×2日（計8時間）</td></tr>
      <tr><th>含むもの</th><td><?php echo kapp_h(isset($x['includes']) ? $x['includes'] : $x['product'] . ' のソースコード一式（MIT ライセンス）、御社のデータと業務に合わせた設定と改修、使い方と直し方のお伝え'); ?></td></tr>
      <tr><th>含まないもの</th><td><?php echo $SO ? 'サーバーの費用、8時間を超える作業（事前にお見積りします）' : 'サーバーの費用、AI の利用料、8時間を超える作業（事前にお見積りします）'; ?></td></tr>
      <tr><th>対象</th><td>愛知県内の会社さま（名古屋市外は Zoom を中心に）</td></tr>
      <tr><th>ご請求</th><td>1日目に請求書をお渡しします</td></tr>
      <tr><th>お支払い</th><td>2日目の前日までにお願いします</td></tr>
    </table>
    <h3 style="font-size:16px;margin:18px 0 10px">お支払いとご準備の時期</h3>
    <?php echo kapp_2d_timing($SO); ?>
  </section>

  <section class="d2-sec d2-faq">
    <h2>よくある質問</h2>
    <?php foreach ($faq as $qa): ?>
      <details><summary><?php echo kapp_h($qa[0]); ?></summary><p><?php echo kapp_h($qa[1]); ?></p></details>
    <?php endforeach; ?>
  </section>

  <section class="d2-sec">
    <div class="d2-hero" style="margin:0">
      <h2 style="border:0;padding:0;font-size:20px;margin:0 0 8px">まずは、御社のデータで何ができるかをご相談ください</h2>
      <p style="font-size:14.5px;line-height:1.9;margin:0 0 12px"><?php echo $SO ? '2日間の導入のあとも相談したい場合は、' : '2日で作ったあと、ほかの業務もシステムにしたい場合は、'; ?><a href="https://exbridge.jp/ai-it-komon.html#ref=kapp-<?php echo kapp_h($kind); ?>">AI-IT顧問（月16時間・税別16万円）</a>で続けられます。</p>
      <div class="d2-cta"><a class="main" href="<?php echo kapp_h($CONTACT . '#ref=kapp-' . $kind); ?>">相談する</a><a class="sub" href="<?php echo KAPP_2D_SLUG; ?>">シリーズの一覧へ</a></div>
    </div>
  </section>
</main>
<?php
echo kapp_2d_social('kapp-' . $kind, $SO);
kapp_footer();

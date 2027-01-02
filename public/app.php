<?php
/**
 * Kurage App Store — アプリ詳細。
 * 未購入なら注文へ、購入済みならダウンロードへ導く。
 */
require_once __DIR__ . '/kapp_boot.php';
$id = isset($_GET['id']) ? (string)$_GET['id'] : '';
kapp_handle_auth_links('app.php?id=' . rawurlencode($id));

// 紹介した販売代理店。?agent=<Xのアカウント> で来たら注文ページまで引き継ぐ。
// これが無いと、代理店が紹介した成約に手数料を付けられない。
$agent_q = isset($_GET['agent']) ? (string)$_GET['agent'] : '';
$agent_q = preg_match('/^@?[0-9A-Za-z_]{1,20}$/', $agent_q) ? kapp_norm_user($agent_q) : '';
if ($kapp_ref !== '') { $agent_q = $kapp_ref; }   // 30日のうちに先に踏んだリンクが勝つ
if ($agent_q !== '' && session_status() === PHP_SESSION_ACTIVE) { $_SESSION['kapp_agent'] = $agent_q; }
$order_qs = function ($id) use ($agent_q) {
    return 'order.php?app=' . rawurlencode($id) . ($agent_q !== '' ? '&amp;agent=' . rawurlencode($agent_q) : '');
};

$app = kapp_find_app($id);
if (!$app || (isset($app['status']) && $app['status'] !== 'published'
        && !($logged_in && (kapp_norm_user($app['seller']) === $user || $is_admin)))) {
    http_response_code(404);
    kapp_head('見つかりません | Kurage App Store', 'お探しのアプリは見つかりませんでした。',
        'https://kappstore.exbridge.jp/app.php', true);
    kapp_header('アプリ詳細', $logged_in, $user, $is_seller, $is_admin);
    echo '<main class="wrap narrow"><p class="empty-note">お探しのアプリは見つかりませんでした。<br>'
       . '<a href="index.php">アプリ一覧へ戻る</a></p></main>';
    kapp_footer();
    exit;
}

$p = kapp_price_parts($app['price']);
// 価格ごとの本数の上限（kapp_left_at_price・2026-12-12）。null は対象外、0 はこの価格で売り切れ
$left = kapp_left_at_price($app);
// 導入先からいただいた評価（kapp_reviews.php・2026-12-12）。いただいた評価だけを載せる
require_once __DIR__ . '/kapp_reviews.php';
$reviews = kapp_reviews_of($app['id']);
$review_sum = kapp_review_summary($app['id']);
// 分野（kapp_categories.php）。パンくず・「同じ分野の商品」に使う
require_once __DIR__ . '/kapp_categories.php';
$app_cats = kapp_categories_of($app['id']);
$all_cats = kapp_categories();
$short = kapp_short_name($app);
// 開発中の掲載（台帳の dev に「開発中」などを入れる）。システムはまだ無く、導入の相談だけを受け付ける。
// 価格・購入・ダウンロードを出さず、問い合わせへ案内する（2026-10-01 ユーザー決定: 需要が見えてから開発する）
$dev = !empty($app['dev']);
// demo_url が動くデモでなく、記事・カタログ・GitHub を指す商品がある（2027-01-02 実測 26件）。
// そのときは「デモを触る」と書かず「詳しい説明」と書く（全件共通の判定）。
$demo_is_doc = !empty($app['demo_url']) && (bool)preg_match('#^https://(exbridge\.jp/(vibeblog|solution|ai-system)/|kurage\.exbridge\.jp/oss/|github\.com/)#', $app['demo_url']);
// 利用の条件が「購入者の社内利用に限る（再配布不可）」の商品（日本語導入キットなど。本文に書いてある）。
// 中身は手順書・訳・設定で、土台の OSS の本体は含まない。共通の定型文の「ソースコード同梱の MIT・再配布が可能」
// 「完成品」は当てはまらないので、この商品では言い方を変える（2026-12-23 PMDA の照会で、本文との食い違いを指摘された）
// 2026-12-24 PMDA の2回目の照会: 定型文がまだ残っていた（ソースコード同梱・設計マニュアル付属・PHP のサーバー・
// 項目を足す／AI で判定を自動化・バイブカスタマイズ・5時間の導入支援）。導入キットはソフトを同梱せず、PHP も要らず、
// 税別10万円未満なので、どれも当てはまらない。この商品では出さないか、キットの言い方に変える。
// 判定は「導入キットで、本文に再配布不可とある」。本文の言葉だけだと、データの利用条件に「再配布不可」と書いた
// 業務システム（災害危険区域マップ）まで巻き込んでいた。
require_once __DIR__ . '/kapp_kaikiri.php';
$kit_terms = kapp_kit_terms($app);
// contact.php は ?subject= で相談内容の欄を埋める（どの商品からの相談かが残る。ref は simpletrack で数える）
// 計測の ref は #ref= に置く決まり（?ref= は Google・Bing が別URLとして拾う。2026-11-19）。#form へ飛ばすので ref は付けない
// 2026-12-22: 導入の相談（topic=consult）。製品名と来たページを問い合わせへ渡し、どの商品ページから相談が来たかを残す
$contact_url = 'https://exbridge.jp/contact.php?topic=consult&p=' . rawurlencode($short)
    . '#ref=kappstore-consult-' . rawurlencode($app['id']) . '&from=' . rawurlencode('https://kappstore.exbridge.jp/app.php?id=' . $app['id']);
$seller = kapp_find_seller($app['seller']);
$owned = $logged_in && ($p['total'] === 0 ? false : kapp_has_paid($user, $app['id']));
$canonical = 'https://kappstore.exbridge.jp/app.php?id=' . rawurlencode($app['id']);

// 商品ごとの構造化データ。検索結果に価格と在庫が出る。
$p_head = kapp_price_parts($app['price']);
$product_ld = array(
    '@context'    => 'https://schema.org',
    '@type'       => 'Product',
    'name'        => $app['name'],
    'description' => mb_strimwidth($app['summary'], 0, 300, '…', 'UTF-8'),
    'url'         => $canonical,
    'image'       => !empty($app['image'])
        ? 'https://kappstore.exbridge.jp/kapp_media/' . $app['image'] : null,
    'brand'       => array('@type' => 'Organization', 'name' => '株式会社エクスブリッジ'),
    // 鮮度の申告。台帳の updated_at をそのまま使う（無ければ created_at）。
    'dateModified' => date('c', (int)(!empty($app['updated_at']) ? $app['updated_at']
                                     : (!empty($app['created_at']) ? $app['created_at'] : time()))),
    'offers'      => array(
        '@type'         => 'Offer',
        'price'         => (string)$p_head['total'],
        'priceCurrency' => 'JPY',
        'availability'  => $left === 0 ? 'https://schema.org/SoldOut' : 'https://schema.org/InStock',
        'url'           => $canonical,
        'seller'        => array('@type' => 'Organization', 'name' => 'Kurage App Store'),
    ),
);
// 商品データから正確なFAQを組む（可視のFAQ節と一致させる＝ガイドライン準拠）。
if ($dev) { unset($product_ld['offers']); }   // 価格は未定。偽の価格を構造化データに書かない
// 導入先の評価（画面に出している評価と同じものだけ。kapp_reviews.php）
if ($review_sum) {
    $product_ld['aggregateRating'] = array('@type' => 'AggregateRating', 'ratingValue' => (string)$review_sum['avg'],
        'reviewCount' => $review_sum['count'], 'bestRating' => '5', 'worstRating' => '1');
    $product_ld['review'] = array();
    foreach ($reviews as $rv) {
        $one = array('@type' => 'Review',
            'reviewRating' => array('@type' => 'Rating', 'ratingValue' => (string)(int)$rv['rating'], 'bestRating' => '5', 'worstRating' => '1'),
            'author' => array('@type' => 'Organization', 'name' => $rv['by']));
        if (!empty($rv['comment'])) { $one['reviewBody'] = $rv['comment']; }
        $product_ld['review'][] = $one;
    }
}
$faq_items = array();
// 「◯◯システム 買い切り」で探す人に届ける問い（2026-11-18 ユーザー指示）。題名の軸はオンプレミスのまま、FAQ の先頭と見出しで拾う
require_once __DIR__ . '/kapp_kaikiri.php';
$kaikiri_qa = kapp_kaikiri_qa($app, $p_head['total']);
if ($kaikiri_qa) { $faq_items[] = $kaikiri_qa; }
// 「どんなときに使うか」。人が検索するのは商品名ではなく困りごとなので、
// その言葉が本文に1度も無いと検索にも引っかからず、AIも用途を答えられない。
// 用途の一覧は kapp_usecases.php に1か所だけ持つ（llms.txtと同じもの）。
require_once __DIR__ . '/kapp_usecases.php';
// 買い手の言葉で聞かれる質問への答え（kapp_answers.php）。ChatGPT に聞く人の言い方に答える文を、FAQの先頭に置く（2026-10-31）
require_once __DIR__ . '/kapp_answers.php';
$answers = kapp_answers_of($app['id']);
if (!empty($answers['qa'])) {
    foreach ($answers['qa'] as $qa) { $faq_items[] = $qa; }
}
$use_case = kapp_use_case_of($app['id']);
if ($use_case !== '') {
    $faq_items[] = array('どんなときに使いますか？',
        $use_case . '——そんなときのための商品です。'
        . ($demo_is_doc ? '詳しい説明を読んでから購入をご判断ください。' : 'デモを操作してから購入をご判断ください。'));
}
$faq_items[] = array('ライセンスは？', $kit_terms
    ? 'この商品（手順書・訳文・設定一式）は、' . $kit_terms . '土台のオープンソースの本体は同梱しておらず、導入するときに各開発元が公開しているものを取得します。そのライセンスは各開発元のものに従います。'
    : (!empty($app['license']) ? $app['license'] : 'MIT') . 'ライセンスです。ソースコードを同梱し、商用利用・改変・再配布が自由に行えます。');
if (!empty($app['requires'])) {
    $faq_items[] = array('動作環境・設置方法は？',
        '設置先は「' . $app['requires'] . '」です。FTPでファイルを置くだけで動きます。');
}
if (!empty($app['demo_url'])) {
    $faq_items[] = array('購入前に試せますか？',
        $demo_is_doc
            ? '導入の手順と画面を、詳しい説明（' . $app['demo_url'] . '）で確かめてから購入できます。'
            : 'はい。デモで実際に触って、気に入ってから購入できます（' . $app['demo_url'] . '）。');
}
if (!$kit_terms) {
$faq_items[] = array('AIエージェントで改造・拡張できますか？',
    'できます。Claude Code等のAIエージェント向けの設計マニュアルが付属し、触れてよい範囲を宣言したうえで安全に変更を頼めます。');
}
// 題名の軸はオンプレミス（月14,800）。「買い切り」は検索の入口としては弱い（業務システム 買い切り は月0件）が、
// 本文・FAQ では併記してよい（2026-10-04 ユーザー）。2026-11-03 ユーザー「業務システムが安価に、保守契約の必要がなく、
// 買い切りで購入できることを伝えたい」→ 買い切り・保守契約なしを FAQ に書き、ChatGPT などが答えにそのまま使えるようにする
$faq_items[] = array('月額はありますか？買い切りですか？',
    ((int)$p_head['total'] === 0 ? '無料です。月額料金はありません。自社のサーバーに置いて運用できます。' : '買い切りです。月額料金はありません。価格はデジタルコンテンツ（' . ($kit_terms ? '手順書・訳文・設定一式' : 'ソフトウェア一式') . '）の商品代金で、ライセンス料・使用料ではありません。' . ($kit_terms ? '自社のサーバーに置いて使います。' : '自社のサーバーに置くオンプレミス型で、社内で内製化できます。')));
if ($kit_terms) {
$faq_items[] = array('保守契約は必要ですか？',
    '必要ありません。保守契約を結ばなくても使い続けられます。この商品は手順書・訳文・設定一式で、ソフトウェアの本体は同梱していません。同梱の手順書と設定ファイルは、購入した会社の中で直せます。');
// 設置と設定だけの2日間の導入のサービス（kapp_2days_episodes.php の setup_only の回）がある商品は、それも案内する（2026-12-25 PMDA の照会）
$kit_2d = '';
$kit_purpose = '';   // 使用目的を限る商品の、購入前の同意の文（回の定義の kit_purpose。2026-12-28 PMDA の5回目の照会）
$kit_confirm = '';   // 当社が設置するときに確認書をいただく商品の文（回の定義の kit_confirm）
foreach ((require __DIR__ . '/kapp_2days_episodes.php') as $ek => $ev) {
    if (isset($ev['app']) && $ev['app'] === $app['id'] && !empty($ev['setup_only'])) {
        $kit_2d = $ek;
        $kit_purpose = isset($ev['kit_purpose']) ? $ev['kit_purpose'] : '';
        $kit_confirm = isset($ev['kit_confirm']) ? $ev['kit_confirm'] : '';
        break;
    }
}
$faq_items[] = array('導入支援はありますか？',
    'この商品の代金に、導入支援は含まれていません。同梱の手順書に沿って、ご自身で導入していただく商品です。当社に頼みたいときは、'
    . ($kit_2d !== '' ? '2日間の導入のサービス（1日4時間×2日・税別10万円。https://kappstore.exbridge.jp/ai-2days-' . $kit_2d . '）か、' : '')
    . 'AI-IT顧問契約の中で、手順書どおりの設置と設定を承ります。' . $kit_confirm);
$faq_items[] = array('AI-IT顧問契約を結ぶと無料になりますか？',
    'なります（キャンペーン・期限未定）。愛知県内のAI-IT顧問契約（月16時間・税別160,000円）の期間中は、この商品の代金をいただかず、当社が手順書どおりに設置・設定します。詳細は https://exbridge.jp/ai-it-komon.html をご覧ください。');
} else {
$faq_items[] = array('保守契約は必要ですか？',
    '必要ありません。保守契約を結ばなくても使い続けられます。ソースコードを同梱しているので、直したいところはClaude CodeなどのAIを使って自社で直せます。'
    . '手を借りたいときは、税別10万円以上の商品なら5時間以内の導入支援がつき、それを超える支援は顧問契約で承ります。');
if ((int)$p_head['total'] > 0) {
$faq_items[] = array('導入支援はありますか？',
    ((int)$p_head['amount'] >= 100000 ? 'あります。この商品は税別10万円以上なので、' : '税別10万円以上の商品をご購入の場合、')
    . '5時間以内の導入支援・カスタマイズサポートをリモートで行います。御社サーバーへの設置・初期設定・自社の業務に合わせた小さな変更を、当社のエンジニアが画面を共有しながら一緒に進めます。導入が不安な方は、購入前に https://exbridge.jp/contact.php からご相談ください。5時間を超える支援は顧問契約で承ります。');
$faq_items[] = array('AI-IT顧問契約を結ぶと無料になりますか？',
    'なります（キャンペーン・期限未定）。愛知県内のAI-IT顧問契約（月16時間・税別160,000円）の期間中に構築できる商品は、デジタルコンテンツの商品代金をいただかず、当社が構築・設定します。ソースコードごと御社の資産として残ります。詳細は https://exbridge.jp/ai-it-komon.html をご覧ください。');
}
}
if ($dev) {
    // 開発中の商品は、ライセンス・設置・月額の定型FAQが当てはまらない。台帳の faq（[質問, 答え] の配列）と、開発状況の1問だけにする
    $faq_items = array();
    if (!empty($app['faq']) && is_array($app['faq'])) {
        foreach ($app['faq'] as $qa) { if (is_array($qa) && count($qa) === 2) { $faq_items[] = $qa; } }
    }
    $faq_items[] = array('いつから使えますか？導入の相談はできますか？',
        '現在開発中です。導入を検討している自治体・会社・事務所からのご相談を受け付けており、ご要望に合わせて開発の順番と仕様を決めます。'
        . '問い合わせ先: ' . $contact_url);
}
// 2026-12-17 サービスの掲載（X-Direct Kurage 保守サービス）。購入は service_url（/helpdesk/ など）で受ける。
// ソフトウェアの定型FAQ（ライセンス・買い切り・保守契約は不要・導入支援）は当てはまらないので、台帳の faq だけにする
$service = !$dev && !empty($app['service_url']);
if ($service) {
    $faq_items = array();
    if (!empty($app['faq']) && is_array($app['faq'])) {
        foreach ($app['faq'] as $qa) { if (is_array($qa) && count($qa) === 2) { $faq_items[] = $qa; } }
    }
}
$faq_ld = array('@context' => 'https://schema.org', '@type' => 'FAQPage', 'mainEntity' => array());
foreach ($faq_items as $qa) {
    $faq_ld['mainEntity'][] = array(
        '@type' => 'Question', 'name' => $qa[0],
        'acceptedAnswer' => array('@type' => 'Answer', 'text' => $qa[1]));
}
$video_ld = null;
if (!empty($app['video_url'])) {
    $video_ld = array(
        '@context' => 'https://schema.org', '@type' => 'VideoObject',
        'name' => $app['name'] . ' 紹介動画（15秒）',
        'description' => mb_strimwidth($app['summary'], 0, 200, '…', 'UTF-8'),
        'contentUrl' => $app['video_url'],
        'thumbnailUrl' => !empty($app['image'])
            ? 'https://kappstore.exbridge.jp/kapp_media/' . $app['image'] : null,
        'uploadDate' => date('c', (int)(!empty($app['updated_at']) ? $app['updated_at'] : time())),
    );
}
$breadcrumb_ld = array(
    '@context' => 'https://schema.org', '@type' => 'BreadcrumbList',
    'itemListElement' => array(
        array('@type' => 'ListItem', 'position' => 1, 'name' => 'Kurage App Store',
              'item' => 'https://kappstore.exbridge.jp/'),
        array('@type' => 'ListItem', 'position' => 2, 'name' => $app['name'],
              'item' => $canonical),
    ),
);
if ($app_cats) {   // 分野をはさむ（Kurage App Store › 分野 › 商品）
    $c0 = $app_cats[0];
    $breadcrumb_ld['itemListElement'] = array(
        $breadcrumb_ld['itemListElement'][0],
        array('@type' => 'ListItem', 'position' => 2, 'name' => $all_cats[$c0]['name'], 'item' => kapp_category_url($c0)),
        array('@type' => 'ListItem', 'position' => 3, 'name' => $app['name'], 'item' => $canonical),
    );
}
$ld_items = array($product_ld, $faq_ld, $breadcrumb_ld);
if ($video_ld) { $ld_items[] = $video_ld; }
$jsonld = json_encode($ld_items,
                      JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);

// OGPは商品画像を使う。出品者がSNSで紹介したとき、店のロゴではなく
// その商品が出るようにする（宣伝してもらう前提の店なので、ここは要）。
$ogp = !empty($app['image'])
    ? 'https://kappstore.exbridge.jp/kapp_media/' . $app['image'] : '';

// title/description は台帳の seo_title / seo_desc を優先する。
// 商品名は「何であるか」を表す名前で、検索で打たれている語とは限らない。
// 実際に検索されている語(キーワードプランナー実測)を先頭に置いた文言を
// 台帳側に持たせ、無ければ従来どおり商品名と要約から組む。
$seo_title = !empty($app['seo_title'])
    ? $app['seo_title'] : $app['name'] . ' | Kurage App Store';
$seo_desc  = !empty($app['seo_desc'])
    ? $app['seo_desc'] : mb_strimwidth($app['summary'], 0, 110, '…', 'UTF-8');

kapp_head(
    $seo_title,
    $seo_desc,
    $canonical,
    false,
    $jsonld,
    $ogp
);
kapp_header('アプリ詳細', $logged_in, $user, $is_seller, $is_admin);
?>
<main class="wrap narrow">
<section>
  <p style="font-size:12.5px"><a href="index.php">Kurage App Store</a><?php if ($app_cats): ?> › <a href="c-<?php echo kapp_h($app_cats[0]); ?>"><?php echo kapp_h($all_cats[$app_cats[0]]['name']); ?></a><?php endif; ?></p>
  <h1><?php echo kapp_h($app['name']); ?></h1>
  <?php /* 「タイトルとURLをコピー」。X や LINE で紹介するときに使う（VWork Blog と同じ作り・kpayload/scripts/build-vibeblog.ts）。
           コピーする中身は data-copy に入れて、スクリプトで組み立て直さない（題の記号や改行で壊れないように）。 */ ?>
  <div class="vb-share"><button type="button" class="vb-copy" data-copy="<?php echo kapp_h($app['name'] . "\n" . $canonical); ?>">
    <span class="vb-copy-label">タイトルとURLをコピー</span></button></div>
  <script>
  (function(){
    var DONE='コピーしました', FAIL='コピーできませんでした';
    function flash(b,msg){
      var l=b.querySelector('.vb-copy-label'), keep=b.getAttribute('data-orig')||l.textContent;
      b.setAttribute('data-orig',keep); b.setAttribute('data-done','1'); l.textContent=msg;
      clearTimeout(b._t); b._t=setTimeout(function(){ l.textContent=keep; b.removeAttribute('data-done'); },1800);
    }
    function legacy(text){
      var a=document.createElement('textarea');
      a.value=text; a.setAttribute('readonly','');
      a.style.position='fixed'; a.style.left='-9999px';
      document.body.appendChild(a); a.select();
      var ok=false; try{ ok=document.execCommand('copy'); }catch(e){}
      document.body.removeChild(a); return ok;
    }
    document.addEventListener('click', function(ev){
      var b=ev.target.closest && ev.target.closest('.vb-copy');
      if(!b) return;
      var text=b.getAttribute('data-copy')||'';
      if(navigator.clipboard && navigator.clipboard.writeText){
        navigator.clipboard.writeText(text).then(function(){ flash(b,DONE); },
          function(){ flash(b, legacy(text)?DONE:FAIL); });
      } else {
        flash(b, legacy(text)?DONE:FAIL);
      }
    });
  })();
  </script>
  <?php /* 「○○とは、〜です」の定義文。AI検索はこの形の1文を引用するため、
           要約の先頭文から機械的に組む（kgeo監査の definitions が0点だった対策）。 */ ?>
  <p class="lead" style="overflow-wrap:anywhere"><?php echo nl2br(kapp_h($app['summary'])); ?></p>
  <?php if (!$dev && $kaikiri_qa): ?><h2 style="font-size:16px;margin:6px 0 10px">買い切りの<?php echo kapp_h(kapp_kaikiri_term($app['id'])); ?>（月額なし・オンプレミス）</h2><?php endif; ?>

<?php if (isset($app['status']) && $app['status'] !== 'published'): ?>
  <p class="ok">この出品は<b>下書き</b>です。公開するまで一覧には表示されません。</p>
<?php endif; ?>

<?php if (!empty($app['video_url'])): ?>
  <?php /* 15秒PV。台帳の video_url に絶対URLを入れると画像の代わりに出す。
           自動再生はしない（ナレーション付きなので、音を消して勝手に流す意味がない）。 */ ?>
  <p style="margin-bottom:18px">
    <video src="<?php echo kapp_h($app['video_url']); ?>" controls playsinline preload="metadata"
           <?php /* 台帳の video_poster(絶対URL・製品名入りサムネ)を優先。無ければ商品画像。 */ ?>
           <?php if (!empty($app['video_poster'])): ?>poster="<?php echo kapp_h($app['video_poster']); ?>"<?php elseif (!empty($app['image'])): ?>poster="kapp_media/<?php echo kapp_h($app['image']); ?>"<?php endif; ?>
           <?php /* 縦長（ショート・1080×1920）は幅いっぱいにすると画面の2倍の高さになるので、高さを画面の8割までにして中央に置く。
                    横長は幅で決まる高さが8割より低いので、これまでどおり幅いっぱい（2026-12-11 Sculta キットの解説動画で追加）。 */ ?>
           style="width:auto;height:auto;max-width:100%;max-height:80vh;margin:0 auto;border-radius:16px;border:1.5px solid var(--panel-line);display:block;background:#000"></video>
  </p>
<?php elseif (!empty($app['image'])): ?>
  <p style="margin-bottom:18px">
    <img src="kapp_media/<?php echo kapp_h($app['image']); ?>" alt="<?php echo kapp_h($app['name']); ?>"
         style="border-radius:16px;border:1.5px solid var(--panel-line);display:block">
  </p>
<?php endif; ?>

  <?php $external = empty($app['file']) && !$service; /* 配布ファイルを持たない=公式サイト(LP)で配布する掲載（サービスは除く） */ ?>
  <div class="gate">
    <?php if ($review_sum): ?>
    <div class="kapp-review">
      <span class="stars" aria-label="5段階中<?php echo kapp_h($review_sum['avg']); ?>"><?php echo kapp_stars(round($review_sum['avg'])); ?></span>
      <b><?php echo number_format($review_sum['avg'], 1); ?></b>
      <span>導入先の評価</span>
      <?php foreach ($reviews as $rv): ?>
      <small><?php echo kapp_h($rv['by']); ?>（<?php echo kapp_h($rv['note']); ?>）<?php if (!empty($rv['comment'])): ?>：「<?php echo kapp_h($rv['comment']); ?>」<?php endif; ?></small>
      <?php endforeach; ?>
    </div>
    <?php endif; ?>
    <?php if ($dev): ?>
      <p class="price"><?php echo kapp_h($app['dev']); ?><small>導入のご相談を受付中</small></p>
      <?php if ($p['amount'] > 0): /* 開発中でも価格を決めてある商品（2026-10-23 ktrackloop）。購入ボタンは出さず相談で受ける */ ?>
      <p style="font-size:15px;font-weight:700;margin-top:8px"><?php echo number_format($p['amount']); ?>円（税別）<small style="font-weight:400">／税込 <?php echo number_format($p['total']); ?>円</small></p>
      <p style="font-size:13.5px;margin-top:6px">このシステムは開発中です。ご要望を伺い、御社の業界に合わせて構築します。お申し込みはお問い合わせから承ります。</p>
      <?php else: ?>
      <p style="font-size:13.5px;margin-top:6px">このシステムは開発中です。使いたい自治体・会社・事務所のご要望を伺い、開発の順番と仕様を決めます。価格はご相談のうえでお見積りします。</p>
      <?php endif; ?>
    <?php elseif ($p['total'] === 0): ?>
      <p class="price">無料<small><?php echo $external ? '公式サイトで配布' : 'ダウンロードいただけます'; ?></small></p>
    <?php else: ?>
      <p class="price"<?php if ($left === 0 && !$owned): ?> style="text-decoration:line-through;color:var(--abyss-soft)"<?php endif; ?>><?php echo number_format($p['total']); ?>円<small>税込</small></p>
      <p style="font-size:13.5px;margin-top:6px">
        本体 <?php echo number_format($p['amount']); ?>円 ＋ 消費税 <?php echo number_format($p['tax']); ?>円</p>
      <?php if ($left !== null && !$owned): ?>
        <?php if ($left > 0): ?>
      <p class="kapp-limit">先行応援価格・残り<?php echo (int)$left; ?>本<small>この価格は<?php echo kapp_price_limit($app); ?>本限定です。売り切れたあとは価格が上がります。</small></p>
        <?php else: ?>
      <p class="kapp-limit" style="border-color:var(--panel-line);color:var(--abyss)">この価格での販売は終了しました<small>この価格は<?php echo kapp_price_limit($app); ?>本限定でした。次の価格は準備中です。ご購入をご希望の方はお問い合わせください。</small></p>
        <?php endif; ?>
      <?php endif; ?>
      <?php if (!$service): ?>
      <?php if ($kit_terms): ?>
      <p style="font-size:12.5px;color:var(--abyss-soft);margin-top:8px">価格はデジタルコンテンツ（手順書・訳文・設定一式）の商品代金です。土台のオープンソースの本体は含まず、導入するときに各開発元が公開しているものを取得します。ライセンス料・使用料ではありません。</p>
      <?php else: ?>
      <p style="font-size:12.5px;color:var(--abyss-soft);margin-top:8px">価格はデジタルコンテンツ（ソフトウェア一式：ソースコード・同梱データ・手順書）の商品代金です。ソフトウェアは<?php echo kapp_h(!empty($app['license']) ? $app['license'] : 'MIT'); ?>ライセンスなので、ライセンス料・使用料ではありません。</p>
      <?php endif; ?>
      <p style="font-size:13px;margin-top:10px;padding:10px 12px;background:#fff;border:1.5px dashed var(--gold-line);border-radius:10px">🎁 <b>キャンペーン（期限未定）</b>：<a href="https://exbridge.jp/ai-it-komon.html#price">AI-IT顧問契約</a>（愛知県内・月16時間）<?php echo $kit_terms ? 'の期間中は、この商品の代金なしで、当社が手順書どおりに設置・設定します。' : 'の期間中に構築できる商品は、商品代金なしで当社が構築します。'; ?></p>
      <?php endif; ?>
    <?php endif; ?>
    <?php if (!$service && $kit_terms): ?>
    <p style="font-size:13px;margin-top:10px;padding:10px 12px;background:#f1f7fb;border:1.5px solid #bcd4e6;border-radius:10px">🛠 <b>設置と設定を当社に頼むときは顧問契約で</b>：<a href="https://exbridge.jp/ai-it-komon.html#ref=kappstore-komon-<?php echo kapp_h($app['id']); ?>">AI-IT顧問</a>（月16時間）の契約中は、この商品の御社サーバーへの設置と設定を、同梱の手順書どおりに、当社が顧問の時間の中で行います。この商品の代金に、導入支援は含まれていません。<?php echo kapp_h($kit_confirm); ?></p>
    <?php elseif (!$service): ?>
    <?php /* 2026-10-31 ユーザー指示: 税別10万円以上の購入には5時間以内の導入支援・カスタマイズをリモートで付ける。全商品ページに目立つように（対象商品は「この商品は対象です」） */ ?>
    <p style="font-size:14px;margin-top:12px;padding:12px 14px;background:#e9f6ee;border:2px solid #2f8f5b;border-radius:10px;line-height:1.7">🤝 <b>税別10万円以上のご購入には、5時間以内の導入支援・カスタマイズサポート（リモート）が付きます。</b><?php if (!$dev && $p['amount'] >= 100000): ?> <b style="color:#1f6b42">この商品は対象です。</b><?php endif; ?>
      御社サーバーへの設置・初期設定・自社の業務に合わせた小さな変更を、当社のエンジニアが画面を共有しながら一緒に進めます。<b>導入が不安な方は、購入前にご相談ください。</b>
      <a href="<?php echo kapp_h($contact_url); ?>" style="font-weight:800;white-space:nowrap">事前に相談する →</a></p>
    <p style="font-size:13px;margin-top:10px;padding:10px 12px;background:#f1f7fb;border:1.5px solid #bcd4e6;border-radius:10px">🛠 <b>5時間を超える導入支援・カスタマイズは顧問契約で</b>：<a href="https://exbridge.jp/ai-it-komon.html#ref=kappstore-komon-<?php echo kapp_h($app['id']); ?>">AI-IT顧問</a>か<a href="https://exbridge.jp/ai-sns-komon.html#ref=kappstore-komon-<?php echo kapp_h($app['id']); ?>">AI-SNS顧問</a>（月16時間）の契約中は、この商品の御社サーバーへの設置・設定、自社仕様への変更、運用後の手直しを当社が顧問の時間の中で行います。</p>
    <?php endif; ?>

    <p style="margin-top:16px;display:flex;gap:10px;flex-wrap:wrap">
      <?php if ($dev): ?>
        <a class="btn" href="<?php echo kapp_h($contact_url); ?>" target="_blank" rel="noopener">導入について問い合わせる</a>
        <?php if (!empty($app['demo_url'])): ?>
        <a class="btn ghost" href="<?php echo kapp_h($app['demo_url']); ?>" target="_blank" rel="noopener"><?php echo kapp_h(!empty($app['demo_label']) ? $app['demo_label'] : '関連するシステムを見る'); ?></a>
        <?php endif; ?>
      <?php elseif (!empty($app['demo_url']) && !$external): ?>
        <a class="btn ghost" href="<?php echo kapp_h($app['demo_url']); ?>" target="_blank" rel="noopener">
          <?php echo $demo_is_doc ? '詳しい説明を読む' : 'デモを触ってみる'; ?></a>
      <?php endif; ?>
      <?php if ($service): ?>
        <a class="btn" href="<?php echo kapp_h($app['service_url']); ?>">申し込む</a>
      <?php elseif ($owned): ?>
        <a class="btn" href="download.php?id=<?php echo kapp_h($app['id']); ?>">ダウンロード</a>
      <?php elseif ($external && !empty($app['demo_url'])): ?>
        <a class="btn" href="<?php echo kapp_h($app['demo_url']); ?>" target="_blank" rel="noopener">公式サイトで入手する</a>
      <?php elseif ($p['total'] === 0): ?>
        <a class="btn" href="<?php echo $order_qs($app['id']); ?>">無料で受け取る</a>
      <?php elseif ($left === 0): ?>
        <a class="btn" href="<?php echo kapp_h(kapp_next_price_contact_url($app)); ?>" target="_blank" rel="noopener">次の価格を問い合わせる</a>
      <?php else: ?>
        <a class="btn" href="<?php echo $order_qs($app['id']); ?>">購入する</a>
      <?php endif; ?>
    </p>
    <?php if ($dev): ?>
      <p class="hint">お問い合わせは無料です。開発中のため、仕様や時期はご相談のうえで決めます。</p>
    <?php elseif ($service): ?>
      <p class="hint">お申し込み・お支払い（クレジットカード・銀行振込）と、ご購入後の残り時間の確認は、専用のページで承ります。</p>
    <?php elseif ($owned): ?>
      <p class="hint">ご購入済みです。何度でもダウンロードいただけます。</p>
    <?php elseif ($external): ?>
      <p class="hint">公式サイト（LP）から iPhone 版・Android 版を入手できます。</p>
    <?php elseif (!empty($app['demo_url'])): ?>
      <p class="hint"><?php echo $demo_is_doc ? '詳しい説明でご確認のうえ、ご納得いただいてからご購入ください。' : 'デモでご確認のうえ、ご納得いただいてからご購入ください。'; ?></p>
    <?php endif; ?>

    <?php /* 買ったあと自社仕様に変えるのが普通の使い方なので、買う場所の隣に置く。
             入手方法の表にも同じ導線があるが、そこは購入ボタンより1,000px以上下で読まれない。 */ ?>
    <?php if (!$external && !$owned && !$dev && !$service && !$kit_terms): ?>
    <div class="vibe-customize-cta">
      <p class="vcc-h">このまま使うか、自社仕様に変えるか</p>
      <p class="vcc-b">ソースコード同梱のMITライセンスなので、購入後はご自身で改変できます。
        項目を足す、帳票を社内様式に合わせる、AIで判定や下書きを自動化する——
        その時間が取れないときは、当社が代わりに変更します。</p>
      <p class="vcc-b">動くデモを確認してからのお支払いで、1回110,000円（税込）です。</p>
      <?php
      /* 使い方の実例ページがある商品は、カスタマイズ欄より前にそこへ案内する。
         「できます」より「こう使った」のほうが伝わる。例が増えたらここに足す。 */
      $app_examples = array(
        '9701841975d2ed6a' => array(
          'url'  => 'https://kurage.exbridge.jp/kshuisho-example.html#ref=kappstore-app-9701841975d2ed6a',
          'text' => 'この道具で、まだ聞かれていない論点を見つけて質問主意書を起案した例',
        ),
      );
      $app_ex = isset($app_examples[$app['id']]) ? $app_examples[$app['id']] : null;
      ?>
      <?php if ($app_ex): ?>
        <p class="vcc-b" style="margin:0 0 10px"><a href="<?php echo kapp_h($app_ex['url']); ?>"
           target="_blank" rel="noopener">▸ <?php echo kapp_h($app_ex['text']); ?></a></p>
      <?php endif; ?>
      <?php
      /* この商品を実際にどう変えたか、という例がある商品だけ、そこへ直接飛ばす。
         「できます」より「こう変えた」のほうが伝わる。例が増えたらここに足す。 */
      $vc_cases = array(
        '224e141f77bd07a8' => array(
          'anchor' => '#cases',
          'text'   => 'この商品を、社内の文書管理の検索結果から答えるように変えた例があります',
        ),
      );
      $vc_case = isset($vc_cases[$app['id']]) ? $vc_cases[$app['id']] : null;
      /* まだ受けていないが、この商品なら1回で足せる機能の例。実例（$vc_cases）とは書き分ける。
         広聴の3商品は、自治体のブロードリスニングで「聞いたあとに経過を返す」欄が求められている（2026-10-11 田川市の事例）。 */
      $vc_ideas = array(
        'b80a258f26c448d5' => '集まった意見の話題ごとに、議会や自治体が「その後どう検討したか」を書いて返す「進捗」の欄を足す。',
        '10cb19eab638123f' => '話題の地図の話題ごとに、議会や自治体が「その後どう検討したか」を書いて返す「進捗」の欄を足す。',
        'd88a943736386fb3' => '見つかった合意点ごとに、議会や自治体が「その後どう扱ったか」を書いて返す「進捗」の欄を足す。',
      );
      $vc_idea = (!$vc_case && isset($vc_ideas[$app['id']])) ? $vc_ideas[$app['id']] : null;
      $vc_frag = $vc_case ? $vc_case['anchor'] : ($vc_idea ? '#scope' : '');
      $vc_url  = 'https://kurage.exbridge.jp/vibe-customize.html'
                 . ($vc_frag !== '' ? $vc_frag : '#ref=kappstore-app-' . rawurlencode($app['id']));
      ?>
      <?php if ($vc_case): ?>
        <p class="vcc-b" style="margin-bottom:10px">▸ <?php echo kapp_h($vc_case['text']); ?></p>
      <?php elseif ($vc_idea): ?>
        <p class="vcc-b" style="margin-bottom:10px">たとえば、<?php echo kapp_h($vc_idea); ?>
          意見を聞きっぱなしにせず、住民への説明までを同じ画面で済ませる変更です。こうした機能の追加も、バイブカスタマイズでお受けします。</p>
      <?php endif; ?>
      <a class="btn ghost vcc-btn" href="<?php echo kapp_h($vc_url); ?>"
         target="_blank" rel="noopener"><?php
         echo $vc_case ? 'その実例を見る（バイブカスタマイズ）' : 'この商品を自社仕様に変える（バイブカスタマイズ）'; ?></a>
    </div>
    <?php endif; ?>

    <?php /* AIシステム基盤の提案（2026-12-03 ユーザー指示「kappstoreで販売してるすべてのアプリのページに、AIシステム基盤の提案エリアが必要だね。
             この商品を、紹介・販売しませんか の上に入れて」）。トップ（index.php）と同じ形。価格は書かない。 */
          $kb_ref = 'kappstore-app-kiban-' . preg_replace('/[^0-9a-f]/', '', $id); ?>
    <?php if (!$kit_terms): /* 導入キットは「業務システム」ではないので出さない（2026-12-24 PMDA の照会） */ ?>
    <style>.kiban-offer p a{font-size:14px;line-height:1.4}@media(max-width:480px){.kiban-offer p a{display:block!important;margin-right:0!important;text-align:center;font-size:13px;padding-left:6px!important;padding-right:6px!important}}</style>
    <div class="kiban-offer" style="display:flex;flex-wrap:wrap;gap:16px;align-items:flex-start;margin:18px 0;padding:16px;border:2px solid #0a8f85;border-radius:12px;background:#f2fbf9;color:#17242b">
      <a href="https://exbridge.jp/pdf/ai-system-kiban.pdf#ref=<?php echo kapp_h($kb_ref); ?>" download="ai-system-kiban.pdf" style="flex:0 0 120px;display:block;border:1px solid #d5dee8;border-radius:8px;overflow:hidden;background:#fff;line-height:0"><img src="https://exbridge.jp/pdf/ai-system-kiban.png" alt="AIシステム基盤の説明資料（A4・1枚）" width="992" height="1404" loading="lazy" style="width:100%;height:auto;display:block"></a>
      <div style="flex:1 1 260px;min-width:0">
        <p style="margin:0 0 4px;font-size:12px;font-weight:800;letter-spacing:.08em;color:#0a8f85">ご提案</p>
        <p style="margin:0 0 8px;font-size:18px;font-weight:800;line-height:1.45">AIシステム基盤を、AI-IT顧問契約で作りませんか</p>
        <p style="margin:0 0 12px;font-size:14px;line-height:1.85">Copilot・Gemini・ChatGPT を入れただけでは、業務は自動化されません。AIが受注・メール・会計などの業務システムを直接読んで、書いて、操作できる土台が要ります。このお店の業務システムは、AIが操作できる形で作ってあるので、その土台の部品になります。AI-IT顧問契約の中で、御社の業務に合わせて組み上げます。</p>
        <p style="margin:0"><a href="https://exbridge.jp/pdf/ai-system-kiban.pdf#ref=<?php echo kapp_h($kb_ref); ?>" download="ai-system-kiban.pdf" style="display:inline-block;margin:0 8px 8px 0;padding:10px 14px;border-radius:10px;background:#0a8f85;color:#fff;font-weight:700;text-decoration:none">資料をダウンロード（PDF・A4・1枚）</a><a href="https://exbridge.jp/ai-it-komon.html#ref=<?php echo kapp_h($kb_ref); ?>" style="display:inline-block;margin:0 8px 8px 0;padding:8px 12px;border-radius:10px;border:2px solid #0a8f85;color:#0a8f85;background:#fff;font-weight:700;text-decoration:none">AI-IT顧問契約を見る</a><a href="/ai-2days#ref=<?php echo kapp_h($kb_ref); ?>-2days" style="display:inline-block;margin:0 0 8px;padding:8px 12px;border-radius:10px;border:2px solid #0a8f85;color:#0a8f85;background:#fff;font-weight:700;text-decoration:none">AI業務システムを2日で作る</a></p>
      </div>
    </div>
    <?php endif; ?>

    <?php /* 買う人だけでなく、売りたい人・紹介したい人にも「この商品を扱える」と知ってもらう（2026-09-29）。
             App Store の商品の販売手数料は10%（reseller.html の条件どおり）。無料の商品は手数料が出ないので出さない。 */ ?>
    <?php if (!$external && !$owned && !$service && $p['total'] > 0): ?>
    <div class="partner-cta">
      <p class="pc-h">この商品を、紹介・販売しませんか</p>
      <p class="pc-b">お客様を紹介するだけの「取次」でも、ご自身で提案して売る「販売代理」でもかまいません。
        登録無料・ノルマなし・仕入れなし。</p>
      <p class="pc-b">販売手数料は、この商品の販売価格（税別）の<b>10%</b>。
        <?php if (!$kit_terms): ?>導入のときに自社仕様への改修（バイブカスタマイズ・税別10万円）も決まれば、その<b>30%（3万円）</b>が上乗せになります。
        この商品は業種や業務に合わせて手を入れて使うことが多いので、あわせてご提案いただけます。<?php endif; ?>
        士業・コンサルタント・システム販売の方に。</p>
      <a class="btn ghost pc-btn" href="https://kurage.exbridge.jp/reseller.html#ref=kapp-partner-<?php echo kapp_h($app['id']); ?>"
         target="_blank" rel="noopener">販売代理店・紹介パートナーの条件を見る</a>
    </div>
    <?php endif; ?>

    <?php
    /* 共有ボタン。出品者が自分の商品を広めることが、この店の集客そのもの。
       紹介文まで用意しておかないと「URLをコピーして文章を考える」で止まる。 */
    $share_text = $app['name'] . ' — ' . mb_strimwidth($app['summary'], 0, 70, '…', 'UTF-8');
    $share_url  = $canonical;
    ?>
    <p class="hint" style="margin-top:18px;display:flex;gap:8px;align-items:center;flex-wrap:wrap">
      <span>この商品を紹介する</span>
      <a class="btn ghost" style="padding:6px 14px;font-size:12px"
         href="https://x.com/intent/tweet?text=<?php echo rawurlencode($share_text); ?>&amp;url=<?php echo rawurlencode($share_url); ?>"
         target="_blank" rel="noopener">𝕏 でポスト</a>
      <a class="btn ghost" style="padding:6px 14px;font-size:12px"
         href="https://social-plugins.line.me/lineit/share?url=<?php echo rawurlencode($share_url); ?>"
         target="_blank" rel="noopener">LINE</a>
      <a class="btn ghost" style="padding:6px 14px;font-size:12px"
         href="https://b.hatena.ne.jp/entry/<?php echo kapp_h(preg_replace('#^https?://#', '', $share_url)); ?>"
         target="_blank" rel="noopener">はてブ</a>
      <button type="button" class="btn ghost" style="padding:6px 14px;font-size:12px"
              onclick="navigator.clipboard.writeText('<?php echo kapp_h($share_url); ?>').then(function(){this.textContent='コピーしました';}.bind(this))">
        URLをコピー</button>
    </p>
  </div>

  <?php /* AEOの定義文判定は「見出しの直後の本文」を見る。だから定義文は
           h2 のすぐ下に置く（h1直下のリード文では拾われなかった）。 */ ?>
  <?php /* #about は商品説明の入口。PVのキャプチャや外部からの深いリンクで使う
           （価格欄を写さずに説明だけを撮りたいときの足がかり）。 */ ?>
  <div class="card" id="about">
    <h2><?php echo kapp_h(kapp_short_name($app)); ?>とは</h2>
    <p style="font-size:14px;overflow-wrap:anywhere"><b><?php echo kapp_h(kapp_short_name($app)); ?>とは、</b><?php echo kapp_h(kapp_definition_sentence($app)); ?></p>
<?php if (!empty($answers['guide'])): /* 同じ悩みの解説ページへ（kapp_answers.php）。解説→商品の一方向だったリンクを両方向に */ ?>
    <p style="font-size:13.5px;margin-top:8px;overflow-wrap:anywhere">📖 くわしい解説：<a href="<?php echo kapp_h($answers['guide'][1]); ?>#ref=kappstore-guide-<?php echo kapp_h($app['id']); ?>"><?php echo kapp_h($answers['guide'][0]); ?></a></p>
<?php endif; ?>
<?php if (!empty($app['body'])): ?>
    <?php /* 商品説明はMarkdownで書かれている。段落・見出し・表を含むので p ではなく div で受ける
             （p の中に h4/ul/table は置けず、ブラウザが勝手に閉じて崩れる）。 */ ?>
    <div class="md-body"><?php echo kapp_md($app['body']); ?></div>
<?php endif; ?>
  </div>

<?php if (!$external && !$service && $p['total'] > 0): /* 入手方法の3択（手順書があれば3つ・なければ2つ） */
  $has_guide = !empty($app['guide_url']); $opt = 1; ?>
  <div class="card plain">
    <h2><?php echo kapp_h($short); ?>の入手方法（<?php echo $kit_terms ? ($kit_2d !== '' ? '3' : '2') : ($has_guide ? '4' : '3'); ?>つ）</h2>
    <p style="font-size:13.5px;color:var(--ink-soft);margin:0 0 10px"><?php echo $kit_terms ? ($kit_2d !== '' ? 'ご自身で導入するか、2日間の導入のサービスで当社が設置するか、顧問契約の中で当社が設置するかの3つです。' : 'ご自身で導入するか、顧問契約の中で当社が設置するかの2つです。') : '同じゴールに、あなたに合う入口からどうぞ。'; ?></p>
    <div class="scroll">
    <table class="kv" style="min-width:0">
      <?php if ($kit_terms): ?>
      <tr><th>①キットを購入</th>
        <td>すぐ始めたい方向け。このページで購入し、即ダウンロード（手順書・訳文・設定一式・<?php echo number_format($p['total']); ?>円税込）。同梱の手順書に沿って、ご自身で導入します。</td></tr>
      <?php if ($kit_2d !== ''): ?>
      <tr><th>②2日間の導入のサービス</th>
        <td>当社に設置を頼みたい方向け。<a href="https://kappstore.exbridge.jp/ai-2days-<?php echo kapp_h($kit_2d); ?>">2日間の導入のサービス</a>（1日4時間×2日・税別100,000円・この商品付き）で、当社のエンジニアが同梱の手順書どおりに設置・設定します。開発や機能の変更は行いません。</td></tr>
      <?php endif; ?>
      <?php else: ?>
      <tr><th>①完成品を購入</th>
        <td>すぐ使いたい方向け。このページで購入し、即ダウンロード（ソースコード付き・<?php echo number_format($p['total']); ?>円税込）。AIで自社向けに改変できます。</td></tr>
      <?php endif; ?>
      <?php if ($has_guide): ?>
      <tr><th>②手順書で自作</th>
        <td>作る力を手に入れたい方向け。開発手順書を購入し、Claude CodeなどのAIエージェントで自分の手で開発します。<br>
          <a href="<?php echo kapp_h($app['guide_url']); ?>" target="_blank" rel="noopener">開発手順書を見る（Brain）</a></td></tr>
      <?php endif; ?>
      <?php if ($p['total'] > 0): ?>
      <tr><th>🎁 AI-IT顧問契約で無料</th>
        <td>キャンペーン（期限未定）。愛知県内の<a href="https://exbridge.jp/ai-it-komon.html#price">AI-IT顧問契約</a>（月16時間・税別160,000円）<?php echo $kit_terms ? 'の期間中は、この商品の代金なしで、当社が同梱の手順書どおりに設置・設定します。' : 'の期間中に構築できる商品は、商品代金なしで当社が構築・設定します。'; ?></td></tr>
      <?php endif; ?>
      <?php if ($kit_terms && $kit_confirm !== ''): ?>
      <tr><th>確認書</th><td><?php echo kapp_h($kit_confirm); ?></td></tr>
      <?php endif; ?>
      <?php if (!$kit_terms): ?>
      <tr><th>🛠 顧問契約で導入支援・カスタマイズ</th>
        <td><a href="https://exbridge.jp/ai-it-komon.html#ref=kappstore-table-komon-<?php echo kapp_h($app['id']); ?>">AI-IT顧問</a>（社内の業務システム・サーバー向け）または<a href="https://exbridge.jp/ai-sns-komon.html#ref=kappstore-table-komon-<?php echo kapp_h($app['id']); ?>">AI-SNS顧問</a>（ホームページとXの運用向け）。どちらも月16時間で、契約中はこの商品の設置・設定、自社の業務に合わせた変更、運用後の手直しを当社が行います。契約中は Pro の機能も使えます。</td></tr>
      <tr><th><?php echo $has_guide ? '③' : '②'; ?>この商品を自社仕様に</th>
          <td>「うちの業種・業務に合わせてほしい」方向け。<b>バイブカスタマイズ</b>（110,000円税込）で、この商品を土台に当社が変更します。動くデモを確認してからのお支払いです。<br>
            <a href="https://kurage.exbridge.jp/vibe-customize.html#ref=kappstore-table-<?php echo kapp_h($app['id']); ?>" target="_blank" rel="noopener">バイブカスタマイズを見る</a></td></tr>
        <tr><th><?php echo $has_guide ? '④' : '③'; ?>ゼロから作る</th>
          <td>近い商品が無い、または業務そのものが特殊な方向け。設計書から作る<b>バイブプロトタイプ制作</b>（330,000円税込）です。<br>
            <a href="https://kurage.exbridge.jp/vibe-prototype.html#ref=kappstore" target="_blank" rel="noopener">バイブプロトタイプ制作を見る</a></td></tr>
      <?php endif; ?>
    </table>
    </div>
  </div>
<?php endif; ?>

  <div class="card plain">
    <h2><?php echo kapp_h($short); ?>の販売情報</h2>
    <div class="scroll">
    <table class="kv" style="min-width:0">
      <tr><th>開発元</th><td>
        <?php if ($seller): ?>
          <?php echo kapp_h($seller['name']); ?>
          <?php if (!empty($seller['url'])): ?><br>
            <a href="<?php echo kapp_h($seller['url']); ?>" target="_blank" rel="noopener nofollow">
              <?php echo kapp_h($seller['url']); ?></a>
          <?php endif; ?>
        <?php else: ?>@<?php echo kapp_h($app['seller']); ?><?php endif; ?>
      </td></tr>
      <tr><th>𝕏 アカウント</th><td>
        <a href="https://x.com/<?php echo kapp_h($app['seller']); ?>" target="_blank" rel="noopener nofollow">@<?php echo kapp_h($app['seller']); ?></a>
      </td></tr>
      <?php if (!empty($app['demo_url'])): ?>
      <tr><th><?php echo ($dev || $demo_is_doc) ? '詳しい説明' : 'デモサイト'; ?></th><td>
        <a href="<?php echo kapp_h($app['demo_url']); ?>" target="_blank" rel="noopener"><?php echo kapp_h($app['demo_url']); ?></a>
      </td></tr>
      <?php endif; ?>
      <?php if (!empty($app['filename'])): ?>
      <tr><th>配布ファイル</th><td><?php echo kapp_h($app['filename']); ?>
        <?php if (!empty($app['filesize'])): ?>
          （<?php echo number_format($app['filesize'] / 1024, 0); ?> KB）<?php endif; ?></td></tr>
      <?php endif; ?>
      <tr><th>公開日</th><td><?php echo date('Y年n月j日', (int)$app['created_at']); ?></td></tr>
    </table>
    </div>
  </div>

  <?php if (!$dev): ?>
  <div class="gate">
    <h2 style="margin-top:0"><?php echo kapp_h($short); ?>をご購入前に必ずお読みください</h2>
    <ul>
      <?php if ($kit_terms): ?>
      <?php if ($kit_purpose !== ''): ?>
      <li><b>使用目的に同意のうえ、ご購入ください。</b><?php echo kapp_h($kit_purpose); ?>
        <b>ご購入をもって、この使用目的に同意いただいたものとします。</b>同梱の手順書の最初にも、同じ確認を書いています。</li>
      <?php endif; ?>
      <li><b>動作を保証していません。</b>お客様の環境
        （サーバーの構成・OS やソフトウェアのバージョン・通信の制限など）によっては、手順書のとおりに進まない可能性があります。</li>
      <li><b>ご自身で導入する場合は、AIエージェント（Claude Code / Codex など）を使えることが前提です。</b>
        設置も、つまずいたときの解決も、<b>AIに相談しながらご自身で進めていただく</b>前提の商品です。
        手順書を同梱しています。<?php if ($kit_2d !== ''): ?>2日間の導入のサービスや AI-IT顧問契約の中で当社が設置する場合は、この前提は当たりません。当社のエンジニアが同梱の手順書どおりに進め、この商品の設置のために AI のツールは使わず、お客様に AI のご契約をお願いすることもありません。<?php endif; ?></li>
      <?php else: ?>
      <li><b>これはプロトタイプです。動作を保証していません。</b>お客様の環境
        （サーバー・PHPのバージョン・通信の制限など）によっては、そのままでは動かない可能性があります。</li>
      <li><b>AIエージェント（Claude Code / Codex など）を使えることが前提です。</b>
        設置も、つまずいたときの解決も、<b>AIに相談しながらご自身で進めていただく</b>前提の商品です。
        手順書・設計書・AI向け指示書を同梱しています。</li>
      <?php endif; ?>
      <li><b>お問い合わせに必ずお応えできるとは限りません。</b>
        購入代金に<?php echo (!$service && !$kit_terms && $p['amount'] >= 100000) ? '5時間以内の導入支援を超える' : ''; ?>個別サポートは含まれていません（有償のサポートは別途承ります）。</li>
      <li><b>ノークレーム・ノーリターンでお願いいたします。</b>
        ダウンロード商品の性質上、ご購入後の返品・返金はお受けできません。
        <b><?php echo $demo_is_doc ? '必ず詳しい説明を読んで、ご自身の目で確かめてからご判断ください。' : '必ずデモを触って、ご自身の目で確かめてからご判断ください。'; ?></b></li>
    </ul>
  </div>

  <div class="card plain">
    <h2>そのほかの条件</h2>
    <ul>
      <?php if (!$kit_terms): ?>
      <li>設置には、PHPが動作するレンタルサーバー等のご用意が必要です。詳細は各アプリの説明をご確認ください。</li>
      <?php endif; ?>
      <?php if ($kit_terms): ?>
      <li>必要なサーバーとソフトウェアは、商品の説明の「動作環境」をご確認ください。</li>
      <li>この商品（手順書・訳文・設定一式）は、<?php echo kapp_h($kit_terms); ?>土台のオープンソースの本体は同梱しておらず、そのライセンスは各開発元のものに従います。</li>
      <?php else: ?>
      <li>ソースコードは改変・再配布が可能です。ライセンスは同梱の LICENSE をご確認ください。</li>
      <?php endif; ?>
    </ul>
    <p class="hint">
      <a href="https://kurage.exbridge.jp/terms.html">利用規約</a> ／
      <a href="https://kurage.exbridge.jp/tokusho.php">特定商取引法に基づく表記</a></p>
  </div>
  <?php endif; ?>
</section>

<?php if ($app_cats):
  /* 同じ分野の商品（最大6件）。商品どうしのリンクが1本ずつしか無かった（2026-10-01） */
  $rel = array(); $seen = array($app['id'] => true);
  $pub = array(); foreach (kapp_apps_published() as $a) { $pub[$a['id']] = $a; }
  foreach ($app_cats as $cs) { foreach ($all_cats[$cs]['ids'] as $rid) {
      if (count($rel) >= 6) { break 2; }
      if (isset($seen[$rid]) || !isset($pub[$rid])) { continue; }
      $seen[$rid] = true; $rel[] = $pub[$rid];
  } } ?>
<section style="max-width:760px;margin:18px auto 0">
  <h2 style="font-size:18px;margin:0 0 8px">同じ分野の商品</h2>
  <p style="font-size:13px;margin:0 0 10px">分野: <?php foreach ($app_cats as $cs): ?><a href="c-<?php echo kapp_h($cs); ?>" style="margin-right:10px"><?php echo kapp_h($all_cats[$cs]['name']); ?></a><?php endforeach; ?></p>
  <ul style="margin:0;padding-left:1.2em;line-height:1.9">
  <?php foreach ($rel as $r): ?>
    <li><a href="app.php?id=<?php echo kapp_h($r['id']); ?>"><?php echo kapp_h(kapp_short_name($r)); ?></a>
      <span style="font-size:12.5px;color:var(--abyss-soft)">— <?php echo kapp_h(mb_strimwidth($r['summary'], 0, 60, '…', 'UTF-8')); ?></span></li>
  <?php endforeach; ?>
  </ul>
</section>
<?php endif; ?>

<section style="max-width:760px;margin:18px auto 0;background:var(--foam);border:1px solid var(--panel-line);border-radius:16px;padding:18px 20px;box-shadow:var(--shadow)">
  <h2 style="font-size:18px;margin:0 0 6px;color:var(--abyss)"><?php echo kapp_h($short); ?>のよくある質問</h2>
  <?php /* 質問は必ず見出しタグで出す。details/summary は見出しとして解釈されず、
           AI検索・AEOの「質問見出し」判定に入らない（kgeo監査で0点だった原因）。 */ ?>
  <?php foreach ($faq_items as $qa): ?>
    <div style="border-top:1px solid var(--panel-line);padding:11px 0">
      <h3 style="font-size:15px;font-weight:800;margin:0;color:var(--abyss)"><?php echo kapp_h($qa[0]); ?></h3>
      <p style="margin:6px 0 0;color:var(--abyss-soft);overflow-wrap:anywhere;line-height:1.7"><?php echo kapp_h($qa[1]); ?></p>
    </div>
  <?php endforeach; ?>
</section>
</main>
<?php kapp_footer(); ?>

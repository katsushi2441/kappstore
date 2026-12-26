<?php
/**
 * Kurage App Store — アプリ一覧（トップ）。
 *
 * 買い手はここから探し、デモを触ってから注文する。ログイン不要で閲覧できる
 * （何を売っているか見せてからログインさせる。vibe-prototype.php と同じ方針）。
 *
 * このページは店の説明も兼ねる。「非エンジニアが、買ったあとで自分で
 * 改変・拡張できるプロトタイプの店」という一点を伝えるのが役割で、
 * 検索から来た人が最初に読む文章でもあるため、そこを厚く書いている。
 */
require_once __DIR__ . '/kapp_boot.php';
kapp_handle_auth_links('index.php');

$q = isset($_GET['q']) ? trim((string)$_GET['q']) : '';
$all = kapp_apps_published();
$apps = $all;
if ($q !== '') {
    $hit = array();
    foreach ($apps as $app) {
        $hay = $app['name'] . ' ' . $app['summary'] . ' ' . (isset($app['body']) ? $app['body'] : '');
        if (mb_stripos($hay, $q, 0, 'UTF-8') !== false) { $hit[] = $app; }
    }
    $apps = $hit;
}

$sellers = array();
foreach (kapp_sellers() as $s) { $sellers[kapp_norm_user($s['x'])] = $s; }

/* ---- 構造化データ ----
 * 商品一覧(ItemList)とよくある質問(FAQPage)を出す。検索結果での見え方に効く。 */
$item_list = array();
$all_orders = kapp_orders_all();   // 価格ごとの本数の上限（kapp_left_at_price）を数えるため1回だけ読む
require_once __DIR__ . '/kapp_reviews.php';   // 導入先の評価（一覧のカードに星を出す）
foreach ($all as $i => $app) {
    $p = kapp_price_parts($app['price']);
    $item_list[] = array(
        '@type'    => 'ListItem',
        'position' => $i + 1,
        'item'     => array(
            '@type'       => 'Product',
            'name'        => $app['name'],
            'description' => mb_strimwidth($app['summary'], 0, 200, '…', 'UTF-8'),
            'url'         => 'https://kappstore.exbridge.jp/app.php?id=' . $app['id'],
            'offers'      => array(
                '@type'         => 'Offer',
                'price'         => (string)$p['total'],
                'priceCurrency' => 'JPY',
                'availability'  => kapp_left_at_price($app, $all_orders) === 0 ? 'https://schema.org/SoldOut' : 'https://schema.org/InStock',
            ),
        ),
    );
    if (!empty($app['dev'])) { unset($item_list[count($item_list) - 1]['item']['offers']); }  // 開発中は価格を書かない
}
$faq = array(
    array('業務システムを買い切りで買えますか。',
          'はい。このお店の商品は買い切りです。業務システムは税込99,000円からで、価格はソフトウェア一式の代金です。月額料金・ライセンス料はかかりません。'),
    array('保守契約は必要ですか。',
          '必要ありません。保守契約を結ばなくても使い続けられます。ソースコードを同梱しているので、直したいところはAIを使って自社で直せます。手を借りたいときは、税別10万円以上の商品なら5時間以内の導入支援がつき、それを超える支援は顧問契約で承ります。'),
    array('プログラミングができなくても使えますか。',
          'はい。購入したファイル一式をClaude CodeなどのAIエージェントに渡すと、同梱の手順書を読んで設置まで進みます。設置後の「項目を1つ増やしたい」「文面を変えたい」といった改造も、AIに頼んで進められます。'),
    array('買ったあとで自由に変えられますか。',
          '業務システムはMIT Licenseです。商用利用・改変・再配布・再販が自由に行えます（日本語導入キットは再配布できません。条件は各商品ページに書いています）。ソースコードが手元に残るので、他社に依頼しなくても自分で育てられます。'),
    array('どのくらいの規模のコードですか。',
          '1,000〜2,000行程度に収めています。読めないコードは改変できないため、「全部読めるサイズ」を意図的な上限にしています。'),
    array('動かすのに何が必要ですか。',
          'PHPが動くレンタルサーバーがあれば動きます。データベース・Composer・npmは不要で、FTPでアップロードするだけです。'),
    array('買う前に試せますか。',
          'すべての商品にデモをご用意しています。実際に操作してから購入をご判断ください。'),
    array('必ず動きますか。サポートはありますか。',
          '販売しているのはプロトタイプで、動作を保証していません。お客様の環境によっては、そのままでは動かない可能性があります。設置もつまずいたときの解決も、Claude CodeやCodexなどのAIエージェントに相談しながらご自身で進めていただく前提の商品です。お問い合わせへの対応はお約束できず、購入代金にサポートは含まれていません。ノークレーム・ノーリターンでお願いいたします。'),
    array('AIエージェントを使っていなくても買えますか。',
          'おすすめしていません。設置も改造もAIに相談しながら進める前提で作られているため、Claude CodeやCodexをお使いでない場合は、期待した結果にならない可能性が高くなります。'),
    array('AIエージェントからこの店はどう見えますか。',
          'AIエージェントが読める入口を用意しています。llms.txt(店と全商品の説明)、catalog.json(全商品と買い方・導入方法の機械可読カタログ)、sitemap.xml、各商品ページのProduct型JSON-LDです。決済だけは人間が行い、購入後の設置・改変はAIエージェントで進められます。'),
);
$faq_list = array();
foreach ($faq as $f) {
    $faq_list[] = array(
        '@type' => 'Question', 'name' => $f[0],
        'acceptedAnswer' => array('@type' => 'Answer', 'text' => $f[1]),
    );
}
$jsonld = json_encode(array(
    '@context' => 'https://schema.org',
    '@graph'   => array(
        array('@type' => 'Organization',
              '@id'  => 'https://kappstore.exbridge.jp/#org',
              'name' => 'Kurage App Store',
              'url'  => 'https://kappstore.exbridge.jp/',
              'logo' => 'https://kappstore.exbridge.jp/assets/kurage_avatar.webp',
              'description' => 'オンプレミスで動く業務システム・オープンソース日本語導入キット・AI開発ツールのダウンロードストア。Kurage Projectの一部。',
              'sameAs' => array(
                  'https://kurage.exbridge.jp/',
                  'https://github.com/katsushi2441',
                  'https://x.com/xb_bittensor',
              )),
        array('@type' => 'WebSite', 'name' => 'Kurage App Store',
              'url' => 'https://kappstore.exbridge.jp/',
              'publisher' => array('@id' => 'https://kappstore.exbridge.jp/#org'),
              'description' => 'オンプレミスで動く業務システム、海外オープンソースの日本語導入キット、AI開発ツールのダウンロードストア。業務アプリはClaude Codeが読める設計マニュアルとMITライセンスのソースを同梱。導入キットは共有レンタルサーバー向けの実測手順書。AI開発ツールは設計書づくりなど開発の前工程を助けます。llms.txtと機械可読カタログ(catalog.json)を公開し、AIエージェントからも探せます。'),
        array('@type' => 'ItemList', 'itemListElement' => $item_list),
        array('@type' => 'FAQPage', 'mainEntity' => $faq_list),
    ),
), JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);

kapp_head(
    'オンプレミスの業務システムを買い切りで｜保守契約なし・月額なし',
    '業務システムを、安く、保守契約なしで、買い切りで買えるお店です。業務システムは税込99,000円からで、月額はかかりません。自社のサーバーに置くオンプレミス版で、ソースコード同梱・MITライセンスなのでAIに頼んで改変できます。EspoCRM・FreeScout等の日本語導入キットもあります。全商品にデモがあり、触ってから購入を判断できます。',
    'https://kappstore.exbridge.jp/',
    false,
    $jsonld
);
kapp_header('業務システムと導入キットのお店', $logged_in, $user, $is_seller, $is_admin);
?>
<main class="wrap">
<section>
    <h1>エンジニアがいなくても、業務システムを持てる。</h1>
    <?php /* 2026-11-03 ユーザー「kappstoreの価値をChatGPTに伝えたい」「安価に・保守契約の必要がなく・買い切りで購入できることを伝えたい」。AIが引用しやすい定義の一文を見出しの直下に */ ?>
    <p class="define" style="font-size:17px;line-height:1.75;margin:6px 0 14px"><b>Kurage App Store は、業務システムを、安く・保守契約なしで・買い切りで買えるお店です。</b>業務システムは税込99,000円から。月額料金も保守契約もなく、自社のサーバーに置いて、ソースコードごと御社のものになります。</p>
    <p class="concept"><b>AIエージェントが見つけて、導入し、AIエージェントで育てる</b>業務システム。</p>
    <p class="lead">
      業務システムの構築・導入は、これまでエンジニアだけのものでした。
      <b>Kurage App Store は、その敷居を下げるためのお店です。</b><br>
      ここで販売しているのは完成品ではなく、<b>あなたの会社の業務に合わせて「育てられる土台」</b>
      ——実際に動く、業務システムのプロトタイプです。<br>
      現在は業務アプリに加えて、<b>海外オープンソースの「日本語導入キット」</b>
      （EspoCRM・Krayin・FreeScoutなどを共有レンタルサーバーに日本語で立てる実測手順書＋ツール一式）と、
      <b>開発の前工程を助ける「AI開発ツール」</b>（設計書づくりなど。Pythonが動くサーバーで使います）も扱っています。
    </p>
    <div class="campaign" style="background:var(--gold-bg);border:1.5px dashed var(--gold-line);border-radius:14px;padding:14px 18px;margin:0 0 18px;font-size:14px;line-height:1.7">
      🎁 <b>キャンペーン（期限未定）：AI-IT顧問契約を結ぶと、このお店のデジタルコンテンツ商品代金が無料。</b>
      愛知県内・月16時間・税別16万円の顧問契約の期間中に構築できる商品は、商品代金なしで当社が構築・設定します（ソースコードごと御社の資産）。
      <a href="https://exbridge.jp/ai-it-komon.html#price" style="font-weight:800;white-space:nowrap">AI-IT顧問契約の詳細 →</a>
    </div>
    <?php /* 2026-10-31 ユーザー指示: 税別10万円以上の購入には5時間以内の導入支援・カスタマイズをリモートで付ける。トップと各商品ページに目立つように */ ?>
    <div class="support-note" style="background:#e9f6ee;border:2px solid #2f8f5b;border-radius:14px;padding:16px 18px;margin:0 0 18px;font-size:15px;line-height:1.75">
      🤝 <b style="font-size:16px">税別10万円以上の商品をご購入の場合、5時間以内の導入支援・カスタマイズサポートをリモートで行います。</b><br>
      御社サーバーへの設置・初期設定・自社の業務に合わせた小さな変更まで、当社のエンジニアが画面を共有しながら一緒に進めます。
      <b>導入が不安な方は、購入前にご相談ください。</b>
      <a href="https://exbridge.jp/contact.php#ref=kappstore-support" style="font-weight:800;white-space:nowrap">事前に相談する →</a>
    </div>
    <div class="komon-note" style="background:#f1f7fb;border:1.5px solid #bcd4e6;border-radius:14px;padding:14px 18px;margin:0 0 18px;font-size:14px;line-height:1.7">
      🛠 <b>5時間を超える導入支援とカスタマイズは、顧問契約で。</b>
      このお店の商品は、<b>AI-IT顧問</b>（社内の業務システム・サーバー向け）か<b>AI-SNS顧問</b>（ホームページとXの運用向け）の契約を結ぶと、
      御社のサーバーへの設置・設定、自社の業務に合わせた変更（カスタマイズ）、運用が始まってからの手直しを、<b>当社が月16時間の顧問の時間の中で行います</b>。
      契約中は Pro の機能（例：Kurage Security Check Pro）も使えます。
      <span style="white-space:nowrap"><a href="https://exbridge.jp/ai-it-komon.html#ref=kappstore-komon" style="font-weight:800">AI-IT顧問 →</a>　<a href="https://exbridge.jp/ai-sns-komon.html#ref=kappstore-komon" style="font-weight:800">AI-SNS顧問 →</a></span>
    </div>
    <?php /* 2026-11-28 ユーザー指示「kappstore にも AIシステム基盤の PDF を」。このお店の業務システムは AIシステム基盤の部品になる */ ?>
    <div class="aikiban" style="display:flex;flex-wrap:wrap;gap:18px;align-items:flex-start;margin:0 0 18px;padding:16px;border:2px solid #0a8f85;border-radius:14px;background:#f2fbf9">
      <a href="https://exbridge.jp/pdf/ai-system-kiban.pdf#ref=kappstore-kiban" target="_blank" rel="noopener" style="flex:0 0 140px;display:block;border:1px solid #d5dee8;border-radius:8px;overflow:hidden;background:#fff"><img src="https://exbridge.jp/pdf/ai-system-kiban.png" alt="AIシステム基盤の説明資料（A4・1枚）" width="992" height="1404" style="width:100%;height:auto;display:block"></a>
      <div style="flex:1 1 280px;min-width:0">
        <p style="margin:0 0 4px;font-size:12px;font-weight:800;letter-spacing:.08em;color:#0a8f85">ご提案</p>
        <p style="margin:0 0 8px;font-size:19px;font-weight:800;line-height:1.45">AIシステム基盤を、AI-IT顧問契約で作りませんか</p>
        <p style="margin:0 0 12px;font-size:14px;line-height:1.85">Copilot・Gemini・ChatGPT を入れただけでは、業務は自動化されません。AIが受注・メール・会計などの業務システムを直接読んで、書いて、操作できる土台が要ります。このお店の業務システムは、AIが操作できる形で作ってあるので、その土台の部品になります。AI-IT顧問契約の中で、御社の業務に合わせて組み上げます。</p>
        <p style="margin:0"><a href="https://exbridge.jp/pdf/ai-system-kiban.pdf#ref=kappstore-kiban" target="_blank" rel="noopener" style="display:inline-block;margin:0 8px 8px 0;padding:10px 14px;border-radius:10px;background:#0a8f85;color:#fff;font-weight:700;text-decoration:none">資料をPDFで開く（A4・1枚）</a><a href="https://exbridge.jp/ai-it-komon.html#ref=kappstore-kiban" style="display:inline-block;margin:0 8px 8px 0;padding:8px 12px;border-radius:10px;border:2px solid #0a8f85;color:#0a8f85;background:#fff;font-weight:700;text-decoration:none">AI-IT顧問契約を見る</a><a href="/ai-2days#ref=kappstore-kiban-2days" style="display:inline-block;margin:0 0 8px;padding:8px 12px;border-radius:10px;border:2px solid #0a8f85;color:#0a8f85;background:#fff;font-weight:700;text-decoration:none">AI業務システムを2日で作る</a></p>
      </div>
    </div>
    <div class="pillars">
      <div class="pillar">
        <b>🤖 AIが読めるマニュアルを同梱</b>
        <span>これが一番のポイントです。すべての商品に、AIコーディングツール
          <b>Claude Code</b> が理解できる設計マニュアル（仕組み・データの持ち方・拡張の手引き）を
          同梱しています。コードが読めなくても、AIに「この項目を増やして」「この画面をこう変えて」と
          頼むだけで、自分の業務に合わせて作り替えられます。</span>
      </div>
      <div class="pillar">
        <b>🌱 完成品ではなく「土台」</b>
        <span>最小限で動くプロトタイプをお渡しします。最初から100点を目指さず、
          使いながら自社の業務に合わせて少しずつ育てられる——だから安く、早く、自分のものになります。</span>
      </div>
      <div class="pillar">
        <b>🔧 設置も改変も自由</b>
        <span><b>MITライセンス</b>で改変・再販は自由。多くはデータベース不要で、
          お手元のレンタルサーバーにそのまま設置できます。購入前にデモを触って確かめられます。</span>
      </div>
    </div>
    <div class="pillars" style="margin-top:6px">
      <div class="pillar">
        <b>🧩 オンプレミス業務アプリ</b>
        <span>予約受付・勤怠・AI議事録・請求書などの「育てられる土台」。ソースコード込み・MITライセンス・月額なし。</span>
      </div>
      <div class="pillar">
        <b>📘 日本語導入キット</b>
        <span>アプリ以外の商品です。EspoCRM・Krayin・FreeScoutなど<b>無料の海外オープンソース</b>を、
          共有レンタルサーバーに日本語で立てるための<b>実測手順書＋チェックツール＋AI用指示書</b>のセット。
          ソフト本体は無料で入手し、つまずく所だけキットが先回りします。</span>
      </div>
      <div class="pillar">
        <b>🛠 AI開発ツール</b>
        <span>作る前の工程を助ける道具です。AIと対話して<b>システム設計書</b>を作るツールなど。
          こちらは<b>Pythonが動くサーバー</b>と、お手元のLLMが必要で、
          レンタルサーバー向けのアプリとは動作条件が異なります。商品ページに必要な環境を明記しています。</span>
      </div>
    </div>
    <p class="agent-strip">🔎 この店自体、AIエージェントが読める作りです —
      <a href="/llms.txt">llms.txt</a>（店と全商品の説明）・
      <a href="/catalog.json">catalog.json</a>（買い方・導入方法つきの機械可読カタログ）・
      <a href="/sitemap.xml">sitemap.xml</a>・各商品ページのProduct型JSON-LD。
      お使いのAIに「kappstore.exbridge.jp のカタログを読んで、うちに合う業務システムを探して」と頼めます。</p>

  <form method="get" role="search" style="margin-bottom:26px;display:flex;gap:10px;flex-wrap:wrap">
    <input type="text" name="q" value="<?php echo kapp_h($q); ?>"
           aria-label="やりたいことで探す"
           placeholder="やりたいことで探す（例：請求書、注文、監視、見積書）"
           style="flex:1;min-width:240px">
    <button type="submit" class="btn">探す</button>
  </form>

<?php if (!$apps): ?>
  <p class="empty-note">
    <?php echo $q !== '' ? '「' . kapp_h($q) . '」に一致するアプリはありませんでした。' : 'まだ公開中のアプリがありません。'; ?>
  </p>
<?php else: ?>
  <?php /* 分野から探す（2026-10-01）。分野ページが語の受け皿と内部リンクを兼ねる */
  require_once __DIR__ . '/kapp_categories.php'; ?>
  <?php if ($q === ''): ?>
  <?php /* 新着ニュース（2026-11-10 ユーザー「kappstoreのトップには、newsのリンクや新着あるの？」→「作って」）。
           kapp_data/news.json（毎時更新）の新しい5件。見出しは exbridge.jp のニュースのページ（国会の記録つき）へ。
           関数を足すと kapp_lib.php などと名前がぶつかるおそれがあるので、ここに直接書く。 */
  $top_news = @json_decode((string)@file_get_contents(__DIR__ . '/kapp_data/news.json'), true);
  $top_news_items = (is_array($top_news) && !empty($top_news['items'])) ? array_slice($top_news['items'], 0, 5) : array();
  $top_news_label = array('ai' => 'AI', 'security' => 'セキュリティ', 'dx' => 'DX・クラウド', 'bousai' => '防災');
  $top_news_by = array(); if ($top_news_items) { foreach (kapp_apps_published() as $a) { $top_news_by[$a['id']] = $a; } }
  if ($top_news_items): ?>
  <h2 style="font-size:17px;margin:0 0 6px">新着ニュース <span style="font-size:13px;font-weight:400;color:var(--abyss-soft)">（AI・IT・DX・防災・毎時更新）</span></h2>
  <div style="margin:0 0 10px">
  <?php foreach ($top_news_items as $x): $href = $x['ex'] !== '' ? $x['ex'] : $x['url']; ?>
    <div style="border-top:1px solid var(--panel-line);padding:8px 0;overflow-wrap:anywhere">
      <div style="font-size:12px;color:#5b6b70"><?php echo kapp_h(date('n月j日', strtotime($x['day'])) . ' ' . $x['time'] . '　' . $x['source']); ?>　<?php foreach ($x['topics'] as $k): if (!isset($top_news_label[$k])) { continue; } ?><a href="news-<?php echo kapp_h($k); ?>" style="font-size:11.5px;border:1px solid var(--panel-line);border-radius:99px;padding:1px 8px;margin-right:4px;text-decoration:none"><?php echo kapp_h($top_news_label[$k]); ?></a><?php endforeach; ?></div>
      <div style="font-size:15px;font-weight:700;line-height:1.6;margin-top:2px"><?php if ($href === ''): echo kapp_h($x['headline']); elseif ($x['ex'] !== ''): ?><a href="<?php echo kapp_h($href); ?>"><?php echo kapp_h($x['headline']); ?></a><?php else: ?><a href="<?php echo kapp_h($href); ?>" target="_blank" rel="noopener nofollow"><?php echo kapp_h($x['headline']); ?></a><?php endif; ?></div>
      <?php echo kapp_news_app_line(isset($x['apps']) ? $x['apps'] : array(), $top_news_by, 'top-news'); ?>
    </div>
  <?php endforeach; ?>
  </div>
  <style>.top-news-chips .chip{white-space:nowrap;display:inline-block}</style>
  <p class="top-news-chips" style="margin:0 0 26px;font-size:13.5px;line-height:2">
    <a class="chip" href="news">すべてのニュース</a>
    <?php foreach ($top_news_label as $k => $lb): ?><a class="chip" href="news-<?php echo kapp_h($k); ?>"><?php echo kapp_h($lb); ?></a> <?php endforeach; ?>
    <a class="chip" href="seido">業務の制度ニュース</a>
  </p>
  <?php endif; ?>
  <?php /* 「2日(8時間)でエンジニアと一緒につくる AI業務システム」への入口（2026-12-03） */ ?>
  <a href="ai-2days#ref=kapp-top" style="display:block;text-decoration:none;color:inherit;background:linear-gradient(180deg,#e7f3f2,#fff);border:1px solid var(--panel-line);border-left:6px solid var(--teal);border-radius:16px;padding:14px 18px;margin:0 0 24px;overflow-wrap:anywhere">
    <span style="font-size:12.5px;font-weight:700;color:var(--teal-deep)">経営者向け・愛知県内</span>
    <strong style="display:block;font-size:18px;line-height:1.5;margin:2px 0 4px">2日(8時間)でエンジニアと一緒につくる AI業務システム</strong>
    <span style="font-size:14px;line-height:1.8">このストアの業務システム1つのソースコードを土台に、御社のデータで AI から使える業務システムを目の前で作ります。1日4時間×2日・100,000円（税別）。いま作れるのは、<?php $kapp_2d = require __DIR__ . '/kapp_2days_episodes.php'; echo kapp_h(implode('、', array_map(function ($x) { return $x['short']; }, array_values($kapp_2d)))); ?> の<?php echo count($kapp_2d); ?>種類。</span>
  </a>
  <h2 style="font-size:17px;margin:0 0 10px">分野から探す</h2>
  <div class="grid" style="margin-bottom:26px">
  <?php foreach (kapp_categories() as $cs => $cc): ?>
    <a class="item" href="c-<?php echo kapp_h($cs); ?>" style="text-decoration:none;color:inherit">
      <div class="body"><h3><?php echo kapp_h($cc['name']); ?>（<?php echo count($cc['ids']); ?>）</h3>
      <p class="sum"><?php echo kapp_h(mb_strimwidth($cc['lead'], 0, 70, '…', 'UTF-8')); ?></p></div>
    </a>
  <?php endforeach; ?>
  </div>
  <?php /* X-Direct Kurage Mind の区画（2026-12-21 ユーザー「kappstore のトップにも Mind の区画を入れて」）。
           冊数と本6冊（『AIシステム基盤の作り方』『Mindのビジョン』は必ず先頭・残りは新しい順。同日ユーザー指示「2つは必ず入れて」）は、同じサーバーの Mind のデータ（exdirect/mind/data/mind.sqlite）を読むだけで出す。読めなければ区画ごと出さない。
           関数を足すと名前がぶつかるおそれがあるので、ここに直接書く。 */
  $top_mind = array(); $top_mind_n = 0;
  try {
    $top_md = new PDO('sqlite:/home/users/1/exbridge/web/exbridge_jp/exdirect/mind/data/mind.sqlite', null, null, array(PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION, PDO::SQLITE_ATTR_OPEN_FLAGS => PDO::SQLITE_OPEN_READONLY));
    $top_mind_n = (int)$top_md->query("SELECT COUNT(*) FROM books WHERE status='public' AND price_yen>0")->fetchColumn();
    foreach ($top_md->query("SELECT slug,title,subtitle FROM books WHERE status='public' AND price_yen>0 ORDER BY CASE slug WHEN 'ai-kiban' THEN 0 WHEN 'mind-vision' THEN 1 ELSE 2 END, created_at DESC, slug LIMIT 6") as $r) {
      $t = (string)$r['title']; $u = trim((string)$r['subtitle']);
      if ($u === '' && preg_match('/^(.+?)\s*[―｜]\s*(.+)$/u', $t, $m)) { $t = $m[1]; $u = $m[2]; }
      if (preg_match('/^[a-z0-9-]+$/', (string)$r['slug'])) { $top_mind[] = array((string)$r['slug'], $t, $u); }
    }
    $top_md = null;
  } catch (Throwable $e) { $top_mind = array(); }
  if ($top_mind): ?>
  <style>.top-mind{background:linear-gradient(180deg,#e7f3f2,#fff);border:1px solid var(--panel-line);border-radius:16px;padding:16px 18px;margin:0 0 26px;overflow-wrap:anywhere}
  .top-mind h2{font-size:18px;line-height:1.5;margin:2px 0 6px}.top-mind p{font-size:14px;line-height:1.8;margin:0 0 12px}
  .top-mind .bk{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:12px;margin:0 0 12px}
  .top-mind .bk a{display:block;text-decoration:none;color:inherit;font-size:12.5px;line-height:1.5;font-weight:700}
  .top-mind .bk img{display:block;width:100%;height:auto;border:1px solid #e2e8f0;border-radius:4px;box-shadow:0 3px 10px rgba(15,23,42,.15);background:#fff;margin:0 0 6px}
  @media(max-width:720px){.top-mind .bk{grid-template-columns:repeat(3,minmax(0,1fr))}}</style>
  <section class="top-mind" aria-labelledby="top-mind-h">
    <span style="font-size:12.5px;font-weight:700;color:var(--teal-deep)">AIが読める電子書籍のストア</span>
    <h2 id="top-mind-h">X-Direct Kurage Mind</h2>
    <p>このストアの業務システムや導入キットの作り方・入れ方を、電子書籍にして販売しています。時事の調べものの本もあわせて、いま<?php echo (int)$top_mind_n; ?>冊あります。どの本も、Claude Code などの AI に読ませて、AI と一緒に読み進められます。</p>
    <div class="bk">
    <?php foreach ($top_mind as $b): ?>
      <a href="https://www.exdirect.net/mind/<?php echo kapp_h($b[0]); ?>#ref=kapp-top-mind" target="_blank" rel="noopener"><img src="https://www.exdirect.net/mind/pub/<?php echo kapp_h($b[0]); ?>/cover.jpg" alt="電子書籍『<?php echo kapp_h($b[1]); ?>』の表紙" width="960" height="1536" loading="lazy"><?php echo kapp_h($b[1]); ?></a>
    <?php endforeach; ?>
    </div>
    <a class="btn" href="https://www.exdirect.net/mind/#ref=kapp-top-mind" target="_blank" rel="noopener">X-Direct Kurage Mind（クラゲ マインド）の本の一覧を見る</a>
  </section>
  <?php endif; ?>
  <?php endif; ?>
  <?php /* 商品カードは h3。h1 の次が h3 だと見出しの階層が飛ぶので、
           一覧そのものの見出しをここに置く（自社のkseo診断の指摘）。 */ ?>
  <h2 style="font-size:17px;margin:0 0 12px">
    オンプレミスの業務システムとオープンソース日本語導入キット
    <span style="font-size:13px;font-weight:400;color:var(--abyss-soft)">（全<?php echo count($apps); ?>商品・月額なし・ソースコード同梱）</span>
  </h2>
  <div class="grid">
  <?php foreach ($apps as $app): $p = kapp_price_parts($app['price']); ?>
    <article class="item">
      <a class="thumb<?php echo empty($app['image']) ? ' empty' : ''; ?>"
         href="app.php?id=<?php echo kapp_h($app['id']); ?>">
        <?php if (!empty($app['image'])): ?>
          <img src="kapp_media/<?php echo kapp_h($app['image']); ?>" alt="<?php echo kapp_h($app['name']); ?>" loading="lazy">
        <?php else: ?>🪼<?php endif; ?>
      </a>
      <div class="body">
        <h3><a href="app.php?id=<?php echo kapp_h($app['id']); ?>"><?php echo kapp_h($app['name']); ?></a></h3>
        <p class="sum"><?php echo kapp_h(mb_strimwidth($app['summary'], 0, 84, '…', 'UTF-8')); ?></p>
        <div class="foot">
          <?php if (!empty($app['dev'])): ?>
            <span class="yen"><?php echo kapp_h($app['dev']); ?><?php if ($p['amount'] > 0) { echo ' ' . number_format($p['amount']) . '円<small>税別</small>'; } ?></span><span class="tag">要お問い合わせ</span>
          <?php elseif ($p['total'] === 0): ?>
            <span class="yen">無料</span><span class="tag free">FREE</span>
          <?php else: ?>
            <span class="yen"><?php echo number_format($p['total']); ?>円<small>税込</small></span>
            <?php $left = kapp_left_at_price($app, $all_orders); ?>
            <?php if ($left === 0): ?><span class="tag soldout">この価格は終了</span>
            <?php elseif ($left !== null): ?><span class="tag limit">先行応援価格・残り<?php echo (int)$left; ?>本</span><?php endif; ?>
          <?php endif; ?>
          <?php if (!empty($app['demo_url'])): ?><span class="tag">デモあり</span><?php endif; ?>
          <?php $rsum = kapp_review_summary($app['id']); if ($rsum): ?><span class="tag review" title="導入先の評価（名古屋の企業）"><?php echo kapp_stars(round($rsum['avg'])); ?> 導入先の評価</span><?php endif; ?>
        </div>
        <p style="font-size:11.5px;color:var(--abyss-soft)">
          販売：<?php
            $sk = kapp_norm_user($app['seller']);
            echo kapp_h(isset($sellers[$sk]) ? $sellers[$sk]['name'] : '@' . $app['seller']);
          ?>
        </p>
      </div>
    </article>
  <?php endforeach; ?>
  </div>
<?php endif; ?>
</section>

<section>
  <?php /* 買う前に必ず読ませる。売っているのはプロトタイプであり、
           動かないことがある前提。ここを曖昧にすると必ず揉める。 */ ?>
  <div class="gate">
    <h2 style="margin-top:0">ご購入前に必ずお読みください</h2>
    <p>
      当ストアで販売しているのは<b>プロトタイプ</b>です。完成品でも、
      サポート付きの製品でもありません。次の3点にご同意いただける方だけ、ご購入ください。
    </p>
    <ul>
      <li><b>動かないことがあります。</b>お客様の環境（サーバー・PHPのバージョン・
        通信の制限など）によっては、そのままでは動作しない可能性があります。
        <b>動作を保証していません。</b></li>
      <li><b>AIエージェントを使えることが前提です。</b>設置も、つまずいたときの解決も、
        <b>Claude Code や Codex に相談しながらご自身で進めていただく</b>前提の商品です。
        そのための手順書・設計書・AI向け指示書を同梱しています。
        <b>AIをお使いにならない方には販売していません。</b></li>
      <li><b>お問い合わせに必ずお応えできるとは限りません。</b>個別のご質問・不具合のご相談に、
        対応をお約束できません。有償のサポートは別途承りますが、
        <b>購入代金にサポートは含まれていません。</b></li>
    </ul>
    <p>
      <b>ノークレーム・ノーリターンでお願いいたします。</b>
      ダウンロード商品の性質上、ご購入後の返品・返金はお受けできません。
      <b>すべての商品にデモをご用意しています</b>ので、必ず実際に触れて、
      ご自身の目で確かめてからご判断ください。
    </p>
  </div>
</section>

<section>
  <div class="card plain">
    <?php /* AEOの定義文判定は「見出しの直後の本文」を見るので、h2の直下に置く。 */ ?>
    <h2>Kurage App Store とは</h2>
    <p>
      <b>Kurage App Store とは、</b>自社のサーバーに置いて内製化できる業務システムを、ダウンロードで販売するストアです。
      全商品にソースコードとAIエージェント向けの設計マニュアルが付き、購入後は自分やAIで改変できます。
      月額料金はありません。購入前にデモを触って確認できます。
    </p>

    <h2>完成品を買うと、変えられなくなる</h2>
    <p>
      業務システムを外注すると、たいていこうなります。作ってもらった直後は満足します。
      半年経つと業務が変わって合わなくなる。直したいけれど自分では触れないので、また見積もりを取る。
      小さな変更に数十万円かかる。だんだん頼まなくなり、Excelで回避するようになる。
    </p>
    <p>
      <b>完成品は、渡された瞬間から劣化していきます。</b>変えられないからです。
    </p>
    <p>
      かといって、ゼロから作るのも現実的ではありません。AIがあっても、非エンジニアが白紙から
      業務システムを立ち上げるのは重い。「何をどう持つか」という判断が先に来るからです。
    </p>
    <p><b>その中間が、これまで売られていませんでした。</b></p>
  </div>
</section>

<section>
  <div class="card plain">
    <h2>なぜ非エンジニアでも改変できるのか</h2>
    <p>「AIがあるから」だけでは足りません。改変できる形で作ってあるからです。</p>
    <ul>
      <li><b>全部読めるサイズ。</b>1本あたり1,000〜2,000行程度に収めています。
        読めないコードは改変できません。だから機能を盛らず、<b>読める上限</b>を先に決めています。</li>
      <li><b>なぜそうしたかが書いてある。</b>コード中のコメントに設計の理由を残しています。
        理由が書かれていないと、AIは良かれと思って安全側の作りを外してしまいます。</li>
      <li><b>AIへの指示書が同梱。</b><code>CLAUDE.md</code> / <code>AGENTS.md</code> /
        <code>INSTALL.md</code> を入れてあります。AIに渡せば、設置手順を読んでそのまま進みます。</li>
      <li><b>改造の練習問題つき。</b>「項目を1つ増やす」から始めて、
        少しずつ自分のものにしていく順序を用意しています。</li>
      <li><b>業務システムはMIT License。</b>商用利用・改変・再配布・再販が自由です（日本語導入キットは再配布できません）。
        買った方が改造して、自分のブランドで売っても構いません。</li>
    </ul>
  </div>
</section>

<section>
  <div class="card plain">
    <h2>触ってから買えます</h2>
    <p>
      ソフトを買わない最大の理由は「自社で使えるか分からない」です。
      スクリーンショットと機能一覧では、この不安は消えません。<b>触れば10秒で分かります。</b>
    </p>
    <p>
      当ストアの商品には<b>すべてデモがついています</b>。実際に操作し、
      画面と動きを確かめてからご購入ください。
    </p>
  </div>
</section>

<section>
  <div class="card plain">
    <h2>ご購入からご利用までの流れ</h2>
    <ul>
      <li><b>デモを触る</b> — 各アプリのデモサイトで、実際の動きをご確認ください。</li>
      <li><b>注文して決済</b> — 𝕏 でログインし、銀行振込または PayPal でお支払いいただきます。請求書PDFを発行できます。</li>
      <li><b>ダウンロード</b> — お支払い後、この画面からダウンロードできます。</li>
      <li><b>AIに渡して設置</b> — ダウンロードした一式を Claude Code などのAIエージェントに渡すと、
        設置手順書と設計書が同梱されているので、そのまま構築まで進められます。</li>
      <li><b>自分で育てる</b> — 業務が変わったら、AIに頼んで直します。他社への依頼は要りません。</li>
    </ul>
    <p class="hint">動作環境・設置方法は、アプリごとの詳細画面に記載しています。</p>
  </div>
</section>

<section>
  <div class="card plain">
    <h2>動作環境</h2>
    <p>
      <b>PHPが動くレンタルサーバーがあれば動きます。</b>
      データベース・Composer・npm・常駐プロセスは不要で、FTPでアップロードするだけです。
    </p>
    <p>
      日本の小さな会社が持っているのは、たいていPHPが動く共有サーバーです。
      そこにデータベースの設定から始めさせると、多くの方がそこで止まります。
      <b>届く相手を増やすために、必要な条件をここまで下げています。</b>
    </p>
  </div>
</section>

<section>
  <div class="card plain">
    <h2>よくあるご質問</h2>
    <?php foreach ($faq as $f): ?>
    <h3 style="font-size:15px;margin-top:16px"><?php echo kapp_h($f[0]); ?></h3>
    <p style="font-size:14px"><?php echo kapp_h($f[1]); ?></p>
    <?php endforeach; ?>
  </div>
</section>

<section>
  <div class="card plain">
    <h2>出品をお考えの方へ</h2>
    <p>
      当ストアの方針は3つです。<b>買った人がAIに渡すだけで設置できること</b>、
      <b>デモを触ってから買えること</b>、<b>改変が自由であること</b>。
      この3つを満たさないものは並べていません。
    </p>
    <p>
      出品にご興味のある方は<a href="sellers.php">開発元の登録</a>からご連絡ください。
      現在は準備中のため承認制です。
    </p>
  </div>
</section>
</main>
<script defer src="https://kurage.exbridge.jp/js/oss-banners.js?v=20260822" data-ref="oss-lp-kappstore"></script>
<?php kapp_footer(); ?>

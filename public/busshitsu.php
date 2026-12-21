<?php
/**
 * Kurage App Store — 化学物質ページ（/busshitsu/<番号>・一覧 /busshitsu/）。2026-12-21 ユーザー了承「その名前で2つとも作って」。
 *
 * 1物質1ページ。化管法（PRTR）の指定化学物質の一覧と、安衛法のラベル表示・SDS 交付の義務の対象物の一覧を、
 * 法令の名称（別名を含む）が一致するもので結び、「その物質がどの法令の一覧に、何番で、いつから載っているか」を出す。
 *
 * 決まり（変えないこと）:
 * - 法令の事務の情報だけを出す（番号・区分・名称・いつから・出どころと版）。有害性・毒性・健康影響・GHS 分類・用途・取り扱い方は書かない。
 * - CAS 登録番号は載せない（再配布に CAS の許可が要る）。
 * - 照合は名称の一致による目安。最終の判断は化学物質管理者・届出先・所轄が行う、と各ページに書く。
 * - 元の一覧は製品（kprtr・kkagaku）に同梱のものの写し（busshitsu_src/・scripts/sync_busshitsu_data.sh）。ここで中身を直さない。
 *
 * 番号: 化管法の物質は政令番号（1-001・2-001）。安衛法だけの物は区分と番号（s2-123・s2-2-2〔＝別表第2の2の2〕・r9-24・r3-1）。
 * 両方の一覧にある物は政令番号のページが正本（安衛法の番号でも開けるが canonical は政令番号）。
 */
require_once __DIR__ . '/kapp_boot.php';
require_once __DIR__ . '/kapp_busshitsu.php';

list($E, $ALIAS) = kb_entities();
$id = isset($_GET['id']) ? strtolower(trim((string)$_GET['id'])) : '';
kapp_handle_auth_links($id === '' ? 'busshitsu.php' : 'busshitsu.php?id=' . rawurlencode($id));

/* ================= 一覧 ================= */
if ($id === '') {
    $n1 = 0; $nt = 0; $n2 = 0; $na = 0; $both = 0;
    $g = array('t' => array(), '1' => array(), '2' => array(), 'a' => array());
    foreach ($E as $eid => $e) {
        if ($e['p']) {
            if ($e['p']['kind'] === 1) { $n1++; if ($e['p']['tokutei']) { $nt++; $g['t'][$eid] = $e; } else { $g['1'][$eid] = $e; } }
            else { $n2++; $g['2'][$eid] = $e; }
            if ($e['a']) { $both++; }
        } else { $na++; $g['a'][$eid] = $e; }
    }
    $total = count($E);
    $title = '化学物質の法規制一覧｜化管法（PRTR）と安衛法ラベル・SDS の対象 ' . number_format($total) . '物質';
    $desc = '化管法の第一種・第二種指定化学物質（政令番号・管理番号・特定第一種）と、労働安全衛生法でラベル表示・SDS 交付の義務の対象になる物（施行日つき）を、1物質1ページで引ける一覧です。' . number_format($total) . '物質・両方の一覧にある物 ' . number_format($both) . '。';
    $canon = KB_BASE . 'busshitsu/';
    $ld = array(
        array('@context' => 'https://schema.org', '@type' => 'CollectionPage', 'name' => '化学物質の法規制一覧', 'url' => $canon, 'description' => $desc, 'inLanguage' => 'ja',
              'dateModified' => kb_data_date() ?: null, 'mainEntity' => array('@id' => KB_BASE . 'busshitsu/#dataset'),
              'isPartOf' => array('@type' => 'WebSite', 'name' => 'Kurage App Store', 'url' => KB_BASE)),
        array('@context' => 'https://schema.org') + kb_dataset_ld($total, $desc),
        array('@context' => 'https://schema.org', '@type' => 'BreadcrumbList', 'itemListElement' => array(
            array('@type' => 'ListItem', 'position' => 1, 'name' => 'Kurage App Store', 'item' => KB_BASE),
            array('@type' => 'ListItem', 'position' => 2, 'name' => '化学物質の法規制一覧', 'item' => $canon))),
    );
    kb_head($title, $desc, $canon, false, json_encode(kb_ld_clean($ld), JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES));
    kapp_header('化学物質の法規制一覧', $logged_in, $user, $is_seller, $is_admin);
    echo kb_style() . '<main class="wrap"><section>'
       . '<p style="font-size:12.5px"><a href="index.php">Kurage App Store</a> › 化学物質の法規制一覧</p>'
       . '<h1>化学物質の法規制一覧（化管法・安衛法）</h1>'
       . '<p class="lead" style="overflow-wrap:anywhere">化管法（PRTR）の指定化学物質と、労働安全衛生法でラベル表示・SDS 交付の義務の対象になる物を、法令の一覧から1物質1ページにしました。'
       . number_format($total) . '物質のうち、化管法の第一種指定化学物質 ' . $n1 . '（うち特定第一種 ' . $nt . '）・第二種指定化学物質 ' . $n2 . '、安衛法の一覧にだけ名称がある物 ' . number_format($na) . '。化管法の物質のうち ' . $both . ' は、安衛法の一覧にも同じ名称（別名を含む）で載っています。' . kb_lead_source() . '</p>' . kb_meta_line($total)
       . '<p><input id="kb-q" type="search" placeholder="物質名で絞り込む（例：トルエン）" style="width:100%;max-width:520px;font-size:16px;padding:9px 12px;border:1px solid var(--panel-line);border-radius:10px"></p>'
       . '</section>';
    $sec = array('t' => '化管法 特定第一種指定化学物質', '1' => '化管法 第一種指定化学物質', '2' => '化管法 第二種指定化学物質', 'a' => '安衛法 ラベル表示・SDS 交付の義務の対象物（化管法の一覧に同じ名称が無い物）');
    foreach ($sec as $k => $label) {
        echo '<section class="kb-sec"><h2 class="kb-h2">' . kapp_h($label) . '（' . number_format(count($g[$k])) . '）</h2><ul class="kb-list">';
        foreach ($g[$k] as $eid => $e) {
            echo '<li><a href="busshitsu/' . kapp_h($eid) . '">' . kapp_h(mb_strimwidth($e['name'], 0, 60, '…', 'UTF-8')) . '</a></li>';
        }
        echo '</ul></section>';
    }
    echo kb_disclaimer() . kb_guides('kapp-busshitsu-index') . kb_sources() . '</main>'
       . '<script>(function(){var q=document.getElementById("kb-q");if(!q)return;q.addEventListener("input",function(){var v=q.value.trim();document.querySelectorAll(".kb-list li").forEach(function(li){li.style.display=(!v||li.textContent.indexOf(v)>=0)?"":"none";});});})();</script>';
    kapp_footer();
    exit;
}

/* ================= 1物質 ================= */
$primary = $id;
if (!isset($E[$id]) && isset($ALIAS[$id])) { $primary = $ALIAS[$id]; }
if (!isset($E[$primary])) {
    http_response_code(404);
    kb_head('見つかりません | Kurage App Store', 'お探しの物質のページは見つかりませんでした。', KB_BASE . 'busshitsu/', true, '');
    kapp_header('化学物質の法規制一覧', $logged_in, $user, $is_seller, $is_admin);
    echo '<main class="wrap narrow"><p class="empty-note">お探しの物質のページは見つかりませんでした。<br><a href="busshitsu/">化学物質の法規制一覧へ</a></p></main>';
    kapp_footer();
    exit;
}
$e = $E[$primary];
$p = $e['p']; $a = $e['a'];
$name = $e['name'];
$canon = kb_url($primary);

$tags = array();
if ($p) { $tags[] = $p['kind'] === 1 ? ($p['tokutei'] ? '化管法 特定第一種指定化学物質 ' . $p['no'] : '化管法 第一種指定化学物質 ' . $p['no']) : '化管法 第二種指定化学物質 ' . $p['no']; }
if ($a) { $tags[] = '安衛法 ラベル・SDS の対象' . ($a['from'] !== '' ? '（' . substr($a['from'], 0, 4) . '年' . (int)substr($a['from'], 5, 2) . '月から）' : ''); }
$shortName = mb_strimwidth($name, 0, 40, '…', 'UTF-8');
$title = $shortName . '｜' . implode('・', $tags);

// 冒頭の要約（事実だけ）
$lead = $name . 'は、';
$parts = array();
if ($p) {
    $parts[] = '化管法の' . ($p['kind'] === 1 ? ($p['tokutei'] ? '特定第一種指定化学物質' : '第一種指定化学物質') : '第二種指定化学物質') . '（政令番号 ' . $p['no'] . '・管理番号 ' . $p['kanri'] . '）';
}
if ($a) {
    $parts[] = '労働安全衛生法でラベル表示・SDS 交付の義務の対象になる物（' . kb_sec_short($a['sec']) . ' ' . $a['no'] . '）' . ($a['from'] !== '' ? '。安衛法の一覧には' . kb_date_ja($a['from']) . 'から入ります' : '');
}
$lead .= implode('で、', $parts) . ($a && $a['from'] !== '' ? '。' : 'です。');
if ($p && !$a) { $lead .= '安衛法のラベル表示・SDS 交付の義務の対象物の一覧には、同じ名称（別名を含む）は見つかりませんでした（群の名称で載っていることがあります）。'; }
if ($a && !$p) { $lead .= '化管法の指定化学物質の一覧には、同じ名称（別名を含む）は見つかりませんでした（「〇〇化合物」などの群の名称で載っていることがあります）。'; }
$desc = mb_substr($lead, 0, 150, 'UTF-8');
$lead .= kb_lead_source();

// 関連する物質: 同じ一覧の前後の番号・同じ元素等への換算の群
$keys = array_keys($E);
$rel = array();
if ($p) {
    $plist = array(); foreach (kp_substances() as $s) { if ($s['kind'] === $p['kind']) { $plist[] = $s['no']; } }
    $i = array_search($p['no'], $plist, true);
    for ($j = max(0, $i - 3); $j <= min(count($plist) - 1, $i + 3); $j++) { if ($plist[$j] !== $p['no']) { $rel['near'][] = $plist[$j]; } }
    if ($p['conv'] !== '') { foreach (kp_substances() as $s) { if ($s['conv'] === $p['conv'] && $s['no'] !== $p['no']) { $rel['conv'][] = $s['no']; } } }
}
if ($a) {
    $alist = array(); foreach (kk_bundled_list() as $r) { if ($r[1] === $a['sec']) { $alist[] = $r[0]; } }
    $i = array_search($a['key'], $alist, true);
    for ($j = max(0, $i - 3); $j <= min(count($alist) - 1, $i + 3); $j++) {
        if ($alist[$j] === $a['key']) { continue; }
        $aid = kb_anei_id($alist[$j]);
        $rel['anear'][] = isset($ALIAS[$aid]) ? $ALIAS[$aid] : $aid;
    }
}
$relLabels = array('near' => $p ? '化管法の一覧で前後の政令番号の物質' : '', 'conv' => $p ? '同じ「' . $p['conv'] . '」に換算して数える物質（化管法）' : '', 'anear' => $a ? '安衛法の一覧（' . kb_sec_short($a['sec']) . '）で前後の番号の物' : '');

$faq = array();
if ($p) {
    $faq[] = array($shortName . 'は PRTR の届出の対象ですか？', $p['kind'] === 1
        ? '化管法の' . ($p['tokutei'] ? '特定第一種' : '第一種') . '指定化学物質（政令番号 ' . $p['no'] . '）です。届出の対象になるのは、対象の24業種で常時使用する従業員が21人以上の事業者が、事業所でこの物質を年間 ' . ($p['tokutei'] ? '0.5トン' : '1トン') . '以上取り扱う場合などです（製品の含有率が ' . ($p['tokutei'] ? '0.1' : '1') . '質量%以上のものを数える）。要件は「PRTR届出の手引き」で確かめてください。'
        : '第二種指定化学物質（政令番号 ' . $p['no'] . '）は PRTR の届出の対象ではありません。化管法の SDS の制度の対象です。');
}
if ($a) {
    $faq[] = array($shortName . 'はリスクアセスメントの対象ですか？', '労働安全衛生法でラベル表示・SDS 交付の義務の対象になる物（' . kb_sec_short($a['sec']) . ' ' . $a['no'] . '）は、リスクアセスメント対象物です' . ($a['from'] !== '' ? '（' . kb_date_ja($a['from']) . 'から）' : '') . '。製造し、又は取り扱う事業場ごとに化学物質管理者を選任し（選任すべき事由が発生した日から14日以内）、原材料として新規に採用・変更するときなどにリスクアセスメントを行って記録します（労働安全衛生規則 第12条の5・第34条の2の7・第34条の2の8）。');
}
$faq[] = array($shortName . 'の CAS 番号は載っていますか？', '載せていません。CAS 登録番号は CAS（米国化学会の一部門）の知的財産で、許可なく再配布できないためです。厚生労働省・環境省の一覧で確かめられます（厚生労働省の一覧の注のとおり、対象かどうかは物質名で判断します）。');

$ld = array(
    array('@context' => 'https://schema.org', '@type' => 'WebPage', 'name' => $title, 'url' => $canon, 'description' => $desc, 'inLanguage' => 'ja',
          'about' => array('@type' => 'ChemicalSubstance', 'name' => $name),
          'dateModified' => kb_data_date() ?: null, 'isBasedOn' => kb_ld_sources(),
          'isPartOf' => array(array('@type' => 'WebSite', 'name' => 'Kurage App Store', 'url' => KB_BASE), array('@type' => 'Dataset', '@id' => KB_BASE . 'busshitsu/#dataset', 'name' => '化学物質の法規制一覧', 'url' => KB_BASE . 'busshitsu/'))),
    array('@context' => 'https://schema.org', '@type' => 'BreadcrumbList', 'itemListElement' => array(
        array('@type' => 'ListItem', 'position' => 1, 'name' => 'Kurage App Store', 'item' => KB_BASE),
        array('@type' => 'ListItem', 'position' => 2, 'name' => '化学物質の法規制一覧', 'item' => KB_BASE . 'busshitsu/'),
        array('@type' => 'ListItem', 'position' => 3, 'name' => $shortName, 'item' => $canon))),
    array('@context' => 'https://schema.org', '@type' => 'FAQPage', 'mainEntity' => array_map(function ($qa) {
        return array('@type' => 'Question', 'name' => $qa[0], 'acceptedAnswer' => array('@type' => 'Answer', 'text' => $qa[1]));
    }, $faq)),
);
kb_head($title, $desc, $canon, false, json_encode(kb_ld_clean($ld), JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES));
kapp_header('化学物質の法規制一覧', $logged_in, $user, $is_seller, $is_admin);
echo kb_style() . '<main class="wrap narrow"><section>'
   . '<p style="font-size:12.5px;overflow-wrap:anywhere"><a href="index.php">Kurage App Store</a> › <a href="busshitsu/">化学物質の法規制一覧</a> › ' . kapp_h($shortName) . '</p>'
   . '<h1 style="overflow-wrap:anywhere">' . kapp_h($name) . '</h1><p>';
if ($p) { echo '<span class="kb-tag on">化管法 ' . ($p['kind'] === 1 ? '第一種' : '第二種') . '</span>' . ($p['tokutei'] ? '<span class="kb-tag tk">特定第一種</span>' : ''); }
else { echo '<span class="kb-tag off">化管法の一覧に同じ名称なし</span>'; }
if ($a) { echo '<span class="kb-tag on">安衛法 ラベル・SDS の対象' . ($a['from'] !== '' ? '（' . substr($a['from'], 0, 4) . '年' . (int)substr($a['from'], 5, 2) . '月から）' : '') . '</span>'; }
else { echo '<span class="kb-tag off">安衛法の一覧に同じ名称なし</span>'; }
echo '</p><p class="lead" style="overflow-wrap:anywhere">' . kapp_h($lead) . '</p>' . kb_meta_line(count($E)) . '</section>';

if ($p) {
    echo '<h2 class="kb-h2">化管法（PRTR）の一覧</h2><table class="kb-t">'
       . '<tr><th>区分</th><td>' . ($p['kind'] === 1 ? ($p['tokutei'] ? '特定第一種指定化学物質（第一種指定化学物質のうち施行令第四条で定める物）' : '第一種指定化学物質（施行令 別表第一）') : '第二種指定化学物質（施行令 別表第二）') . '</td></tr>'
       . '<tr><th>政令番号</th><td>' . kapp_h($p['no']) . '</td></tr>'
       . '<tr><th>管理番号</th><td>' . (int)$p['kanri'] . '（令和6年度の届出から、届出書には政令番号に代えて管理番号を書きます）</td></tr>'
       . '<tr><th>政令の名称</th><td>' . kapp_h($p['name']) . '</td></tr>'
       . ($p['disp'] !== $p['name'] ? '<tr><th>算用数字の表記</th><td>' . kapp_h($p['disp']) . '</td></tr>' : '')
       . ($p['alias'] !== '' ? '<tr><th>別名</th><td>' . kapp_h($p['alias']) . '</td></tr>' : '')
       . ($p['conv'] !== '' ? '<tr><th>数え方</th><td>「' . kapp_h($p['conv']) . '」に換算して数えます（元素等への換算・化管法施行令）</td></tr>' : '')
       . '</table>';
    echo '<div class="kb-box"><b>この区分で会社が確かめること（目安）</b><ul style="padding-left:1.2em;margin-top:4px">';
    if ($p['kind'] === 1) {
        echo '<li>届出の対象になるのは、対象の24業種（製造業・燃料小売業・洗濯業・自動車整備業・医療業など）で、常時使用する従業員が21人以上の事業者です（施行令 第三条・第四条）。</li>'
           . '<li>事業所ごとに、この物質の年間取扱量が ' . ($p['tokutei'] ? '0.5トン（特定第一種）' : '1トン') . '以上なら届出の対象です。製品は含有率が ' . ($p['tokutei'] ? '0.1' : '1') . '質量%以上のものを数えます（年間取扱量 ＝ 使用量 × 含有率）。</li>'
           . '<li>届出書には管理番号（' . (int)$p['kanri'] . '）と、大気・公共用水域・土壌への排出量、下水道・事業所の外への移動量を書きます。</li>';
    } else {
        echo '<li>第二種指定化学物質は PRTR の届出の対象ではありません（化管法の SDS の制度の対象です）。</li>';
    }
    echo '</ul><p class="kb-note">要件の細かいところ（特別要件施設・算出の方法）は、経済産業省・環境省「PRTR届出の手引き」と届出先の都道府県等で確かめてください。</p></div>';
}
if ($a) {
    echo '<h2 class="kb-h2">労働安全衛生法（ラベル表示・SDS 交付の義務の対象物）の一覧</h2><table class="kb-t">'
       . '<tr><th>区分</th><td>' . kapp_h(kb_sec_name($a['sec'])) . '</td></tr>'
       . '<tr><th>番号</th><td>' . kapp_h($a['no']) . '</td></tr>'
       . '<tr><th>法令の名称</th><td>' . kapp_h($a['name']) . '</td></tr>'
       . '<tr><th>いつから</th><td>' . ($a['from'] !== '' ? kb_date_ja($a['from']) . 'から一覧に入ります（改正の施行日）' : '施行済み（今の一覧に入っています）') . '</td></tr>'
       . ($a['note'] !== '' ? '<tr><th>法令の備考</th><td>' . kapp_h($a['note']) . '</td></tr>' : '')
       . ($a['old'] !== '' ? '<tr><th>名称の変更</th><td>' . kapp_h($a['chg'] !== '' ? kb_date_ja($a['chg']) . 'から今の名称「' . $a['old'] . '」が変わります' : $a['old']) . '</td></tr>' : '')
       . '</table>';
    echo '<div class="kb-box"><b>この一覧に載っている物で会社が確かめること（目安）</b><ul style="padding-left:1.2em;margin-top:4px">'
       . '<li>この一覧の物はリスクアセスメント対象物です。製造し、又は取り扱う事業場ごとに化学物質管理者を選任します（選任すべき事由が発生した日から14日以内・労働安全衛生規則 第12条の5）。</li>'
       . '<li>原材料等として新規に採用し、又は変更するとき、作業の方法・手順を新規に採用し、又は変更するときなどにリスクアセスメントを行い、対象物の名称・業務の内容・結果・講ずる措置を記録して周知します（同 第34条の2の7・第34条の2の8）。</li>'
       . '<li>この一覧の物を譲渡・提供するときは、ラベル表示と SDS の交付（通知）の義務の対象です。</li>'
       . ($a['from'] !== '' ? '<li>この物は ' . kb_date_ja($a['from']) . 'から一覧に入ります。それまでに、使っている製品の SDS と台帳を確かめておきます。</li>' : '')
       . '</ul><p class="kb-note">最終の判断は化学物質管理者が行い、所轄の労働基準監督署の案内や厚生労働省の資料で確かめてください。</p></div>';
}
foreach ($relLabels as $k => $label) {
    if (empty($rel[$k])) { continue; }
    echo '<h2 class="kb-h2">' . kapp_h($label) . '</h2><ul class="kb-list">';
    foreach (array_unique($rel[$k]) as $rid) {
        if (!isset($E[$rid])) { continue; }
        echo '<li><a href="busshitsu/' . kapp_h($rid) . '">' . kapp_h(mb_strimwidth($E[$rid]['name'], 0, 50, '…', 'UTF-8')) . '</a></li>';
    }
    echo '</ul>';
}
echo '<h2 class="kb-h2">よくある質問</h2>';
foreach ($faq as $qa) {
    echo '<div style="border-top:1px solid var(--panel-line);padding:10px 0"><h3 style="font-size:15px;margin:0;overflow-wrap:anywhere">' . kapp_h($qa[0]) . '</h3><p style="margin:6px 0 0;line-height:1.8;overflow-wrap:anywhere">' . kapp_h($qa[1]) . '</p></div>';
}
echo kb_disclaimer() . kb_guides('kapp-busshitsu') . kb_sources()
   . '<p style="margin-top:14px"><a class="btn ghost" href="busshitsu/">化学物質の法規制一覧へ（' . number_format(count($E)) . '物質）</a></p></main>';
kapp_footer();

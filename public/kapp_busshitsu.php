<?php
/**
 * 化学物質ページ（/busshitsu/）の部品。busshitsu.php と sitemap.php が使う。説明と決まりは busshitsu.php の冒頭。
 */
require_once __DIR__ . '/busshitsu_src/kprtr_substances.php';
require_once __DIR__ . '/busshitsu_src/kkagaku_list.php';

const KB_BASE = 'https://kappstore.exbridge.jp/';
const KB_EGOV_PRTR = 'https://laws.e-gov.go.jp/law/412CO0000000138';
const KB_EGOV_REI = 'https://laws.e-gov.go.jp/law/347CO0000000318';
const KB_EGOV_SOKU = 'https://laws.e-gov.go.jp/law/347M50002000032';
const KB_ENV_LIST = 'https://www.env.go.jp/chemi/prtr/archive/target_chemi.html';
const KB_MHLW_PAGE = 'https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/0000099121_00005.html';
/** 当社の製品（kappstore の商品ID）と本 */
const KB_APPS = array(
    'ed5566c3e6973f3f' => array('Kurage 化学物質管理台帳', 'SDS の台帳と、安衛法の一覧（ラベル表示・SDS 交付の義務の対象物）との照合、リスクアセスメントの記録'),
    'c2125a1850107084' => array('Kurage PRTR・WDS 台帳', '化管法の対象物質との照合、年間取扱量の集計と届出書の下書き、WDS の作成'),
    'f5b6e025d5205bc7' => array('Kurage 危険物 指定数量台帳', '消防法の危険物の在庫と、保管場所ごとの指定数量の倍数の計算'),
    '46e84150d5cf5968' => array('Kurage 分析データ台帳', 'GC-MS・HPLC・SEM・EDS などの分析データを試料ごとに台帳へ'),
);
const KB_BOOK_URL = 'https://www.exdirect.net/mind/kagaku-kanri';

function kb_nz(string $s): string
{
    $s = mb_convert_kana($s, 'asKV', 'UTF-8');
    $s = str_replace(array('―', '－', '‐', '‑', '–', '−'), '-', $s);
    return preg_replace('/\s+/u', '', $s);
}
/** 名称から「（別名…）」を外して [名称, [別名…]]。 */
function kb_split_alias(string $s): array
{
    $al = array();
    $base = preg_replace_callback('/（別名([^（）]*(?:（[^（）]*）[^（）]*)*)）/u', function ($m) use (&$al) {
        foreach (preg_split('/又は|、/u', $m[1]) as $x) { if (trim($x) !== '') { $al[] = trim($x); } }
        return '';
    }, $s);
    return array($base, $al);
}
function kb_anei_id(string $key): string
{
    // S2-2の2 → s2-2-2
    return strtolower(str_replace('の', '-', $key));
}
function kb_sec_name(string $sec): string
{
    return array('R3' => '労働安全衛生法施行令 別表第3 第1号', 'R9' => '労働安全衛生法施行令 別表第9', 'S2' => '労働安全衛生規則 別表第2')[$sec] ?? $sec;
}
function kb_sec_short(string $sec): string
{
    return array('R3' => '安衛令 別表第3 第1号', 'R9' => '安衛令 別表第9', 'S2' => '安衛則 別表第2')[$sec] ?? $sec;
}
function kb_date_ja(string $d): string
{
    if (!preg_match('/^(\d{4})-(\d{2})-(\d{2})$/', $d, $m)) { return $d; }
    $y = (int)$m[1]; $r = $y - 2018;
    return '令和' . $r . '年' . (int)$m[2] . '月' . (int)$m[3] . '日（' . $y . '年）';
}

/** 物質の台帳を組む。id => [p => 化管法の行|null, a => 安衛法の行|null, name => 表示名]。順は 化管法 第一種→第二種→安衛法だけ。 */
function kb_entities(): array
{
    static $E = null, $alias = null;
    if ($E !== null) { return array($E, $alias); }
    $E = array(); $alias = array();
    $A = array(); $idx = array();
    foreach (kk_bundled_list() as $r) {
        $row = array('key' => $r[0], 'sec' => $r[1], 'no' => $r[2], 'name' => $r[3], 'from' => $r[4], 'note' => $r[5], 'old' => $r[6], 'chg' => $r[7]);
        $A[$r[0]] = $row;
        list($b, $al) = kb_split_alias($r[3]);
        foreach (array_merge(array($b), $al) as $n) { $idx[kb_nz($n)][$r[0]] = 1; }
    }
    $used = array();
    foreach (kp_substances() as $s) {
        $hit = array();
        foreach (array_filter(array($s['disp'], $s['name'], $s['alias'])) as $n) {
            list($b, $al) = kb_split_alias($n);
            foreach (array_merge(array($b), $al) as $x) { foreach ($idx[kb_nz($x)] ?? array() as $k => $_) { $hit[$k] = 1; } }
        }
        $a = null;
        if (count($hit) === 1) { $k = array_key_first($hit); if (!isset($used[$k])) { $a = $A[$k]; $used[$k] = $s['no']; } }
        $E[$s['no']] = array('p' => $s, 'a' => $a, 'name' => kb_disp($s['disp']));
        if ($a) { $alias[kb_anei_id($a['key'])] = $s['no']; }
    }
    foreach ($A as $k => $a) {
        if (isset($used[$k])) { continue; }
        $E[kb_anei_id($k)] = array('p' => null, 'a' => $a, 'name' => kb_disp(kb_split_alias($a['name'])[0]));
    }
    return array($E, $alias);
}

/** 見出し・題名の表記（英数字と記号を半角に。検索の語に合わせる。表の中は法令の表記のまま）。 */
function kb_disp(string $s): string
{
    $s = mb_convert_kana($s, 'a', 'UTF-8');
    return str_replace(array('－', '―', '’', '，'), array('-', '-', "'", ','), $s);
}
function kb_url(string $id): string { return KB_BASE . 'busshitsu/' . $id; }

/** 元の一覧を写した日（busshitsu_src/VERSION.txt の各製品の最後の更新日のうち新しいほう・Y-m-d）。無ければ空。 */
function kb_data_date(): string
{
    static $d = null;
    if ($d !== null) { return $d; }
    $d = '';
    $t = @file_get_contents(__DIR__ . '/busshitsu_src/VERSION.txt');
    if ($t !== false && preg_match_all('/\b(\d{4}-\d{2}-\d{2})\b/', $t, $m)) { $d = max($m[1]); }
    return $d;
}
/** 2026-12-20 → 2026年12月20日 */
function kb_ymd(string $d): string
{
    return preg_match('/^(\d{4})-(\d{2})-(\d{2})$/', $d, $m) ? $m[1] . '年' . (int)$m[2] . '月' . (int)$m[3] . '日' : $d;
}
/** 冒頭の要約に添える出どころの一文（全ページ共通）。 */
function kb_lead_source(): string
{
    $d = kb_data_date();
    return '出どころは e-Gov 法令検索の化管法施行令・労働安全衛生法施行令・労働安全衛生規則の一覧（環境省・厚生労働省の一覧と突き合わせ済み）' . ($d !== '' ? 'で、' . kb_ymd($d) . 'に更新しました。' : 'です。');
}
/** 見出しの下に出す「出典・最終更新日・件数」の1行（全ページ共通）。 */
function kb_meta_line(int $total): string
{
    $d = kb_data_date();
    return '<p class="kb-note" style="margin:4px 0 0;overflow-wrap:anywhere">出典：<a href="' . KB_EGOV_PRTR . '" rel="noopener">化管法施行令</a>・<a href="' . KB_EGOV_REI . '" rel="noopener">安衛令</a>・<a href="' . KB_EGOV_SOKU . '" rel="noopener">安衛則</a>（e-Gov 法令検索）'
        . ($d !== '' ? '／最終更新日：<time datetime="' . kapp_h($d) . '">' . kapp_h(kb_ymd($d)) . '</time>' : '')
        . '／収録：' . number_format($total) . '物質</p>';
}
/** 出典の法令（構造化データの isBasedOn / citation に入れる）。 */
function kb_ld_sources(): array
{
    return array(
        array('@type' => 'Legislation', 'name' => '特定化学物質の環境への排出量の把握等及び管理の改善の促進に関する法律施行令', 'legislationIdentifier' => '平成12年政令第138号', 'url' => KB_EGOV_PRTR),
        array('@type' => 'Legislation', 'name' => '労働安全衛生法施行令', 'legislationIdentifier' => '昭和47年政令第318号', 'url' => KB_EGOV_REI),
        array('@type' => 'Legislation', 'name' => '労働安全衛生規則', 'legislationIdentifier' => '昭和47年労働省令第32号', 'url' => KB_EGOV_SOKU),
    );
}
/** 一覧全体の Dataset（一覧と1物質のページの両方から参照する）。 */
function kb_dataset_ld(int $total, string $desc): array
{
    $d = kb_data_date();
    $o = array('@type' => 'Dataset', '@id' => KB_BASE . 'busshitsu/#dataset', 'name' => '化学物質の法規制一覧（化管法の指定化学物質と安衛法のラベル表示・SDS 交付の義務の対象物）',
        'description' => $desc, 'url' => KB_BASE . 'busshitsu/', 'inLanguage' => 'ja', 'isAccessibleForFree' => true,
        'size' => number_format($total) . '物質',
        'creator' => array('@type' => 'Organization', 'name' => '株式会社エクスブリッジ', 'url' => 'https://exbridge.jp/'),
        'isBasedOn' => kb_ld_sources(),
        'citation' => array('環境省「第一種／第二種指定化学物質リスト」', '厚生労働省「労働安全衛生法に基づくラベル表示・ＳＤＳ交付等の義務対象物質」'));
    if ($d !== '') { $o['dateModified'] = $d; }
    return $o;
}

/** 相対リンクを店のトップに向ける（/busshitsu/… はフォルダの形なので、共通ヘッダーの相対リンクがずれる）。 */
function kb_head(string $title, string $desc, string $canonical, bool $noindex, string $jsonld): void
{
    ob_start();
    kapp_head($title, $desc, $canonical, $noindex, $jsonld);
    $h = ob_get_clean();
    echo preg_replace('/<head>/', "<head>\n<base href=\"" . KB_BASE . "\">", $h, 1);
}

function kb_style(): string
{
    return '<style>.kb-t{width:100%;border-collapse:collapse;margin:8px 0 6px;font-size:14px;background:#fff}'
        . '.kb-t th,.kb-t td{border:1px solid var(--panel-line);padding:7px 10px;text-align:left;vertical-align:top;overflow-wrap:anywhere}'
        . '.kb-t th{background:var(--panel);width:9.5em;font-weight:700}'
        . '.kb-box{background:#fff;border:1px solid var(--panel-line);border-radius:14px;padding:14px 16px;margin:14px 0}'
        . '.kb-tag{display:inline-block;font-size:12px;font-weight:800;border-radius:99px;padding:1px 10px;margin:0 6px 4px 0;border:1px solid var(--panel-line);background:var(--panel)}'
        . '.kb-tag.on{background:#e3f6f3;border-color:#9fd8cf;color:var(--teal-deep)}.kb-tag.off{background:#f4f4f4;color:#66707a}.kb-tag.tk{background:var(--gold-bg);border-color:var(--gold-line);color:#8a5a00}'
        . '.kb-list{display:flex;flex-wrap:wrap;gap:6px 8px;margin:6px 0 10px;padding:0;list-style:none}'
        . '.kb-list a{display:inline-block;border:1px solid var(--panel-line);background:#fff;border-radius:10px;padding:3px 10px;font-size:13px;line-height:1.6;overflow-wrap:anywhere}'
        . '.kb-note{font-size:13px;color:var(--abyss-soft);line-height:1.8}.kb-h2{font-size:18px;margin:22px 0 4px}'
        . '.kb-apps{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px;margin:8px 0}'
        . '.kb-apps a{display:block;background:#fff;border:1px solid var(--panel-line);border-radius:12px;padding:10px 12px;color:inherit}'
        . '.kb-apps b{color:var(--teal-deep)}.kb-apps span{display:block;font-size:13px;color:var(--abyss-soft);line-height:1.7}</style>';
}

/** 当社の製品と本・制度の説明への案内（全ページ共通）。 */
function kb_guides(string $ref): string
{
    $o = '<h2 class="kb-h2">台帳と照合を自社のサーバーで</h2><p class="kb-note">この一覧（法令の番号と名称）は、当社の製品に同梱しているものと同じです。製品では、自社の化学品・SDS の成分をこの一覧と照合し、記録を残せます。</p><div class="kb-apps">';
    foreach (KB_APPS as $id => $a) {
        $o .= '<a href="app.php?id=' . $id . '&amp;ref=' . kapp_h($ref) . '"><b>' . kapp_h($a[0]) . '</b><span>' . kapp_h($a[1]) . '</span></a>';
    }
    $o .= '<a href="' . KB_BOOK_URL . '#ref=' . kapp_h($ref) . '"><b>本『AI駆動 化学物質管理の始め方』</b><span>化学物質管理者・PRTR・危険物・分析データの台帳を、自社サーバーに構築する手順の電子書籍</span></a></div>'
        . '<p class="kb-note">制度の説明：<a href="https://www.exdirect.net/guide/kagaku-busshitsu-kanrisha-toha-sds-daichou-risk-assessment-kiroku#ref=' . kapp_h($ref) . '">化学物質管理者とは（SDS の台帳とリスクアセスメントの記録）</a>・'
        . '<a href="https://www.exdirect.net/guide/prtr-todokede-toha-youken-wds-haikibutsu-data-sheet#ref=' . kapp_h($ref) . '">PRTR の届出とは（要件と WDS）</a>・'
        . '<a href="c-anzen">化学物質・安全衛生・環境の台帳の商品一覧</a></p>';
    return $o;
}

function kb_disclaimer(): string
{
    return '<div class="kb-box kb-note"><b>このページについて</b><br>'
        . 'このページは、法令の一覧に載っている番号・区分・名称と、一覧に入る日（施行日）だけをまとめたものです。物質の有害性・用途・取り扱い方は書いていません。製品の SDS と公的な資料で確かめてください。<br>'
        . '化管法と安衛法の一覧の結び付けは、法令の名称（別名を含む）の一致による目安です。名称の書き方が違う物や、「〇〇化合物」などの群の名称で載っている物は結び付いていないことがあります。対象かどうかの最終の判断は化学物質管理者が行い、届出・許可は届出先の都道府県等・所轄の労働基準監督署などで確かめてください。<br>'
        . 'CAS 登録番号は、再配布に CAS の許可が要るため載せていません。</div>';
}

function kb_sources(): string
{
    return '<h2 class="kb-h2">出どころと版</h2><ul class="kb-note" style="padding-left:1.2em">'
        . '<li>化管法の指定化学物質：特定化学物質の環境への排出量の把握等及び管理の改善の促進に関する法律施行令（平成12年政令第138号）別表第一・別表第二・第四条（<a href="' . KB_EGOV_PRTR . '" rel="noopener">e-Gov 法令検索</a>・版 ' . kapp_h(KP_SUBST_VERSION) . '）</li>'
        . '<li>管理番号・算用数字の表記・別名：環境省「第一種／第二種指定化学物質リスト（2021年改正、2023年4月1日施行）」（<a href="' . KB_ENV_LIST . '" rel="noopener">環境省</a>）を加工して作成。出典：環境省ウェブサイト（公共データ利用規約 第1.0版）。経済産業省「化管法管理番号リスト」と管理番号を突き合わせ済み</li>'
        . '<li>安衛法のラベル表示・SDS 交付の義務の対象物：労働安全衛生法施行令（昭和47年政令第318号）別表第3 第1号・別表第9（<a href="' . KB_EGOV_REI . '" rel="noopener">e-Gov</a>・版 ' . kapp_h(KK_LIST_EGOV_REI) . '）、労働安全衛生規則（昭和47年労働省令第32号）別表第2（<a href="' . KB_EGOV_SOKU . '" rel="noopener">e-Gov</a>・版 ' . kapp_h(KK_LIST_EGOV_SOKU) . '）。厚生労働省「労働安全衛生法に基づくラベル表示・ＳＤＳ交付等の義務対象物質」（令和8年6月5日更新）と番号・名称を突き合わせ済み（<a href="' . KB_MHLW_PAGE . '" rel="noopener">厚生労働省</a>）</li>'
        . '<li>法令の本文は著作権の目的となりません（著作権法第13条）。</li></ul>';
}


/** 構造化データから null の項目を外す（値が無いときに "dateModified": null を出さない）。 */
function kb_ld_clean(array $a): array
{
    $o = array();
    foreach ($a as $k => $v) {
        if ($v === null) { continue; }
        $o[$k] = is_array($v) ? kb_ld_clean($v) : $v;
    }
    return $o;
}

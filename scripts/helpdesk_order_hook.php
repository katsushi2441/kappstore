<?php
/**
 * 保守サービス（/helpdesk/・製品 Kurage Help）の設定に足す決まり。scripts/helpdesk_deploy.py が config.php の末尾に写す。
 *
 * 【何をするか】2026-12-21 ユーザー決定
 * 販売代理店（取次店）の紹介で来たお客様の保守チケットは、/helpdesk/ では売らず、
 * kurage 側の注文ページ（vibe-prototype.php の保守 10時間チケット）で買っていただく。
 * /helpdesk/ で直接買うと、代理店の手数料が出ない（/helpdesk/ は代理店を知らない）。
 * 「保守が続く限り継続報酬」と案内しているのに、2枚目からの買い足しで漏れていた。
 *
 * 【分担は 2026-12-17 のまま】
 * 代理店・手数料の精算は kurage 側（vibe）だけが持つ。/helpdesk/ は時間と消し込みだけ。
 * ここでやるのは「どのお客様を kurage 側へ送るか」を決めることだけで、手数料の計算は持たない。
 * kurage 側で入金済みになると、vibe_helpdesk.php が /helpdesk/ へ時間を足す（お客様のメールアドレスで突き合わせる）。
 *
 * 【紹介元の見つけ方】上から順に
 *   1. kurage 側のお客様の台帳で、同じメールアドレスのお客様に付いている代理店
 *   2. この店（Kurage App Store）の注文で、同じメールアドレスの注文に付いている代理店（新しい順）
 *   3. ブラウザが覚えている紹介元（紹介リンクを踏んでから30日・kurage 側と同じ Cookie）
 * 取扱中（active）の代理店だけ。台帳が読めないときは ''（ここで売る）。
 */
function khelp_hook_order_url(string $email): string
{
    $vd  = defined('KHELP_HOOK_VIBE_DATA') ? KHELP_HOOK_VIBE_DATA : dirname(__DIR__, 2) . '/kurage_exbridge_jp/vibe_data';
    $kap = defined('KHELP_HOOK_KAPP_ORDERS') ? KHELP_HOOK_KAPP_ORDERS : dirname(__DIR__) . '/kapp_data/orders.json';
    $load = function (string $file, string $key): array {
        if (!is_readable($file)) { return []; }
        $d = json_decode((string)@file_get_contents($file), true);
        return (is_array($d) && isset($d[$key]) && is_array($d[$key])) ? $d[$key] : [];
    };
    $norm = function ($s): string { return strtolower(ltrim(trim((string)$s), '@')); };

    $agents = [];
    foreach ($load($vd . '/agents.json', 'agents') as $a) {
        if (is_array($a) && ($a['status'] ?? '') === 'active' && !empty($a['x'])) { $agents[$norm($a['x'])] = $a; }
    }
    if (!$agents) { return ''; }

    $agent = '';
    $email = strtolower(trim($email));
    if ($email !== '') {
        foreach ($load($vd . '/customers.json', 'customers') as $c) {
            if (!is_array($c) || strtolower(trim((string)($c['email'] ?? ''))) !== $email) { continue; }
            $k = $norm($c['agent'] ?? '');
            if ($k !== '' && isset($agents[$k])) { $agent = $k; break; }
        }
        if ($agent === '') {
            foreach (array_reverse($load($kap, 'orders')) as $o) {
                if (!is_array($o) || strtolower(trim((string)($o['email'] ?? ''))) !== $email) { continue; }
                if (!empty($o['spam']) || ($o['status'] ?? '') === 'cancelled') { continue; }
                $k = $norm($o['agent'] ?? '');
                if ($k !== '' && isset($agents[$k])) { $agent = $k; break; }
            }
        }
    }
    if ($agent === '') {
        $k = $norm($_COOKIE['kurage_agent_ref'] ?? '');
        if (preg_match('/^[0-9a-z_]{1,20}$/', $k) && isset($agents[$k])) { $agent = $k; }
    }
    if ($agent === '') { return ''; }

    // 専用の入口（ブランド）を持つ代理店のお客様は、その入口の保守チケットへ
    $brand = (string)($agents[$agent]['brand'] ?? '');
    if (!preg_match('/^[a-z0-9_]{1,30}$/', $brand)) { $brand = 'kurage'; }
    return 'https://kurage.exbridge.jp/vibe-prototype.php?brand=' . rawurlencode($brand)
         . '&plan=maintenance&agent=' . rawurlencode($agent);
}

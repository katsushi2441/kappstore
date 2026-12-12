<?php
/**
 * 導入先からいただいた評価（2026-12-12 ユーザー指示）。
 *
 * 実際に導入して使っている会社からいただいた評価だけを載せる。いただいていない評価は足さない
 * （作り物のレビューは買う人をだまし、検索の構造化データの決まりにも反する）。
 * 社名・業種は出さず「名古屋の企業」とする（ユーザー指示「化学分析まで書かないで、名古屋の企業でいいよ」）。
 * コメントをいただいたら 'comment' に、いただいた文のまま入れる。
 */
function kapp_reviews_all() {
    $nagoya = array('rating' => 5, 'by' => '名古屋の企業', 'note' => '導入して業務で使っている会社からの評価');
    return array(
        '224e141f77bd07a8' => array($nagoya),   // Kurage Light ChatBot
        'c1864cba4ab726b0' => array($nagoya),   // グループウェアコア（kvgwc）
        '56bf3ddd46b5a457' => array($nagoya),   // 業務引き継ぎ（Kurage HR Post khrpost）
        'fe433e5061769cba' => array($nagoya),   // グループウェア（Kurage Vibe Groupware）
        'aab2d76b795ae2f3' => array($nagoya),   // Kurage AI Mail
        '3ef73da280da2715' => array($nagoya),   // 校正・照査システム（Kurage Proofread・2026-12-12 出品）
    );
}

/** その商品の評価（無ければ空の配列） */
function kapp_reviews_of($app_id) {
    $all = kapp_reviews_all();
    return isset($all[$app_id]) ? $all[$app_id] : array();
}

/** 星の文字列（★★★★★） */
function kapp_stars($rating) {
    $r = max(0, min(5, (int)$rating));
    return str_repeat('★', $r) . str_repeat('☆', 5 - $r);
}

/** 平均と件数。評価が無ければ null */
function kapp_review_summary($app_id) {
    $rs = kapp_reviews_of($app_id);
    if (!$rs) { return null; }
    $sum = 0;
    foreach ($rs as $r) { $sum += (int)$r['rating']; }
    return array('avg' => round($sum / count($rs), 1), 'count' => count($rs));
}

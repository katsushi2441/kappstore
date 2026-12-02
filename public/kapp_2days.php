<?php
/**
 * Kurage App Store — 「2日(8時間)でエンジニアと一緒につくる AI業務システム」シリーズ（2026-12-03 ユーザー指示）。
 *
 * 経営者向け。1日4時間×2日（計8時間）・税別10万円・愛知県内。kappstore の当社製品1つのソースコード付きで、
 * バイブコーディングで御社の業務に合わせた AI 対応の業務システムを一緒に作る。AI-IT顧問（月16時間）の手前の入口。
 * 一覧は /<SERIES_SLUG>、各回は /<SERIES_SLUG>-<回の slug>（.htaccess で kapp_2days.php へ。分野ページと同じく平らな形）。
 * 回を増やすときは $EPISODES に足すだけ。題名の先頭は Keyword Planner の実測語（googleads/outputs/kw_2days_*.txt）。
 */
require_once __DIR__ . '/kapp_boot.php';

const KAPP_2D_SLUG = 'ai-2days';
$BASE = 'https://kappstore.exbridge.jp/';
$e = isset($_GET['e']) ? (string)$_GET['e'] : '';
kapp_handle_auth_links(KAPP_2D_SLUG . ($e !== '' ? '-' . $e : ''));

$PRICE_LINE = '1日4時間×2日（計8時間）・100,000円（税別）';
$CONTACT = 'https://exbridge.jp/contact.php';

$EPISODES = array(
    'bi' => array(
        'no' => 1,
        'app' => 'c96057eb101e86e2',
        'product' => 'Kurage BI Base',
        'short' => 'BIツール・売上分析',
        // 実測（2026-12-03 Keyword Planner）: BIツール 12,100（競合低）・ai データ 分析 1,000・売上 分析 260・売上 分析 ai 40・BIツール 中小企業 0
        'title' => 'BIツールをAIで作る｜売上分析・AIデータ分析を2日で、ソースコード付き10万円（愛知県）',
        'h1' => 'BIツールを、2日で御社に。売上の数字に AI が答える分析の画面をつくる',
        'desc' => '売上・受注のデータを読み込み、AIに聞けば数字が出るBIツールを、1日4時間×2日・税別10万円で、御社と一緒にバイブコーディングで開発します。Kurage BI Base のソースコード一式付き。ホームページのレンタルサーバーで動きます。愛知県内の会社さま向け。',
        'lead' => '「先月の売上を得意先別に」「去年の同じ月と比べて」。経営者が知りたい数字を、AI に聞けば答えが出る分析の画面（BIツール）を、御社のデータで2日でつくります。数え方は「数字の定義集」に決めて残すので、聞くたびに数字が変わりません。',
        'pains' => array(
            array('売上の数字を見るのに、毎回 Excel を集計している', '月末に担当者が集計表を作るまで、先月の数字が分からない。急ぎで聞くと、作業を止めてもらうことになる。'),
            array('BIツールを入れたいが、月額と設定が重い', '有名なBIツールは1人いくらの月額で、ダッシュボードを作るにも専門の知識が要る。入れても使われなくなるのが心配。'),
            array('AI に聞いてみたいが、数字を渡すのが怖い', '売上や得意先のデータを、そのまま外のAIサービスに貼るのは避けたい。見せてよい範囲を決めてから使いたい。'),
        ),
        'gets' => array(
            array('データを1種類取り込む', '販売管理ソフトや Excel から書き出した、売上か受注のデータ（CSV・Excel）を1種類取り込み、毎回の取り込み方も残します。'),
            array('数字の定義を5つ決める', '「売上」「粗利」「受注件数」など、御社の数え方を一緒に決めて定義集に書きます。AI は集計の前に必ずこれを読みます。'),
            array('ダッシュボードを1枚', '経営者が毎朝見る数字を1枚に。期間を選んで切り替えられ、決まった時刻にメールでも届きます。'),
            array('AI から聞ける状態に', 'Claude など MCP に対応した AI から、データを読むだけの権限でつなぎます。見せない列は AI からも見えません。'),
            array('ソースコード一式', 'Kurage BI Base のソースコード一式（MIT ライセンス）をお渡しします。月額の利用料はかかりません。'),
        ),
        'days' => array(
            array('1日目・4時間', 'データを見て、数え方を決める', '実際の売上・受注のデータを見せていただき、取り込む形を決めます。その場で AI に取り込みの仕組みを書かせ、「売上」「粗利」などの数え方を一緒に決めて定義集にします。'),
            array('2日目・4時間', '置き場所に入れて、AI から聞けるようにする', '御社のサーバーに Kurage BI Base を入れ、ダッシュボードを1枚作ります。AI につないで、実際に質問して答えを確かめ、使い方と直し方をお伝えします。'),
        ),
        'video' => array('src' => 'https://kurage.exbridge.jp/pv/kbibase-pv-40s.mp4', 'poster' => 'https://kurage.exbridge.jp/pv/kbibase-pv-poster.jpg', 'label' => 'Kurage BI Base の紹介動画（約40秒）'),
        // デモ（架空の会社「くらげ商事」のデータ）の画面。元は kbibase/demo/img
        'need_data' => '売上・受注などのデータを、お使いのソフトや Excel から CSV か Excel で書き出したもの。',
        'shots_note' => '架空の会社「くらげ商事」のデータです。',
        'shots' => array(
            array('assets/2days/bi/dashboard.png', 'ダッシュボード', '受注金額・受注件数・粗利・取引先の数と、日別の推移、担当者別の受注金額。上で期間を選んで切り替えます。'),
            array('assets/2days/bi/question.png', '保存した集計', 'AI が作った集計の結果と、確認した人・使った数字の定義・実行した SQL。人が確かめた集計だけがダッシュボードに出ます。'),
            array('assets/2days/bi/metrics.png', '数字の定義集', '「受注件数」「受注金額」「売上」「粗利」の数え方。AI は集計の前に必ずここを読むので、聞くたびに数字が変わりません。'),
            array('assets/2days/bi/mcplogs.png', 'AIの操作記録', 'AI が定義集を読み、データを調べ、集計して保存するまでの操作が、すべて記録に残ります。'),
        ),
        'faq' => array(
            array('どんなデータを分析できますか？', '販売管理ソフト・会計ソフト・Excel から CSV か Excel で書き出せる、売上・受注などの表のデータです。2日のうちに取り込むのは1種類です。2種類目からは、同じ取り込み方を御社で足せるようにお渡しします。'),
            array('有名なBIツール（Tableau・Power BI など）とは何が違いますか？', 'ダッシュボードを画面で組み立てるのではなく、AI に聞いて集計し、人が確かめた集計だけをダッシュボードに出します。ソースコードごと御社のものになり、1人いくらの月額はかかりません。'),
            array('AI に売上のデータを渡して大丈夫ですか？', 'AI は、決めた表をデータを読むだけの権限で集計します。書き換えはできず、電話番号などの見せない列は AI からも見えません。AI の操作はすべて記録に残ります。'),
        ),
    ),
    'weborder' => array(
        'no' => 2,
        'app' => '88acc4be142bd444',
        'product' => 'Kurage Web Order',
        'short' => '受発注システム・FAX注文のWEB化',
        // 実測（2026-12-03 Keyword Planner）: 受発注システム 720・受注管理システム 390・受注システム 170・web 受発注システム 70・fax 受注 自動化 30
        'title' => '受発注システムを2日で作る｜FAX・電話の注文をWEB受注に、AIで受注管理、ソースコード付き10万円（愛知県）',
        'h1' => '受発注システムを、2日で御社に。FAX・電話の注文を、取引先が自分で入れる WEB 注文にする',
        'desc' => 'FAXや電話で受けている注文を、取引先が自分でWEBから入れる受発注システムを、1日4時間×2日・税別10万円で、御社と一緒にバイブコーディングで開発します。AIから受注を探し、状態を進められます。Kurage Web Order のソースコード一式付き。ホームページのレンタルサーバーで動きます。愛知県内の会社さま向け。',
        'lead' => 'FAXで届いた注文を読み直し、電話の注文を書き取り、販売管理に打ち込む。その手間を、取引先が自分で品番と数量を入れる WEB 注文に置き換える受発注システムを、御社の取引先と商品で2日でつくります。受注は Claude などの AI からも探せて、「受注済にして、出荷は明日ヤマト運輸で」と頼めます。',
        'pains' => array(
            array('FAXの注文を、毎日打ち直している', '読みにくい手書きのFAXを見ながら、品番と数量を販売管理に入れ直している。打ち間違いがあると、出荷してから分かる。'),
            array('電話の注文が、聞き間違いと言った言わないになる', '電話で受けた注文をメモして入力する。品番の聞き間違いや、「その数量は言っていない」が起きる。'),
            array('受発注システムは、月額と取引先ごとの料金が重い', 'クラウドの受発注サービスは月額がかかり、取引先が増えると料金も増える。小さな取引先まで入れにくい。'),
        ),
        'gets' => array(
            array('取引先と商品を入れる', '取引先・品番・得意先別の価格を、お使いの販売管理や Excel から CSV で取り込みます。取引先コードも基幹と合わせます。'),
            array('御社の名前で注文画面を出す', '取引先が品番と数量を並べて注文する画面を、御社の会社名で出します。品番は途中まで打つと候補が出ます。'),
            array('状態とメールを決める', '注文受付→受注済→出荷手配中→出荷済の流れと、取引先に届くメールの差出人・文面を御社に合わせます。'),
            array('AI から受注を扱える状態に', 'Claude など MCP に対応した AI から、受注を探す・状態を進める・送り状番号を入れることができます。注文を消す・金額を変えることはできず、AI の操作はすべて記録に残ります。'),
            array('ソースコード一式', 'Kurage Web Order のソースコード一式（MIT ライセンス）をお渡しします。月額の利用料はかからず、取引先が増えても料金は増えません。'),
        ),
        'days' => array(
            array('1日目・4時間', '取引先・商品・価格を入れて、注文の流れを決める', '御社の取引先と商品の一覧を見せていただき、その場で AI に取り込みの仕組みを書かせて入れます。得意先別の価格、出荷先、状態の流れとメールの文面を一緒に決めます。'),
            array('2日目・4時間', '置き場所に入れて、取引先に案内できるようにする', '御社のサーバーに Kurage Web Order を入れ、取引先への案内の文面と招待のしかたを決めます。AI につないで、実際に受注を探して状態を進め、使い方と直し方をお伝えします。'),
        ),
        'need_data' => '取引先と商品（品番・品名・単価）の一覧を、お使いの販売管理や Excel から CSV か Excel で書き出したもの。得意先別の価格があればそれも。',
        'video' => array('src' => 'https://kurage.exbridge.jp/pv/kweborder-pv.mp4', 'poster' => 'https://kurage.exbridge.jp/pv/kweborder-pv-poster.jpg', 'label' => 'Kurage Web Order の紹介動画（約50秒）'),
        'shots_note' => '架空の商社「株式会社クラゲ食材」と取引先のデータです。',
        'shots' => array(
            array('assets/2days/weborder/order.png', '取引先の「品番で注文」', '取引先が品番と数量を並べて注文します。品番は途中まで打つと候補が出て、単価は得意先別の価格から入ります。出荷先は登録済みから選べます。'),
            array('assets/2days/weborder/admin_orders.png', '商社の受注一覧', '注文受付・受注済・出荷手配中などの状態ごとの件数と、受注の一覧。FAX で届いた注文も、代理入力すると同じ一覧に入ります。'),
            array('assets/2days/weborder/admin_order.png', '受注の明細', '品番・数量・単価と、単価が得意先別の価格か標準単価かの「出どころ」。状態を進めると取引先にメールが届きます。'),
            array('assets/2days/weborder/ailog.png', 'AIの操作記録', 'AI が受注を探し、注文を見て、出荷の情報を入れた流れ。AI のしたことは、すべてここに残ります。'),
        ),
        'faq' => array(
            array('WEB で注文してくれない取引先は、どうなりますか？', 'FAX や電話の注文は、商社の担当者が取引先の代わりに入れる「代理入力」で、同じ受注一覧に入ります。手書きの FAX を AI で読み取る仕組みは、別の回（Kurage OCR Work）で作れます。'),
            array('今の販売管理システムとは、つながりますか？', '受注を CSV で書き出し、販売管理に取り込む形です。取引先コードは販売管理と合わせます。販売管理へ自動でつなぐ作りは8時間を超えることが多いので、事前にお見積りします。'),
            array('AI に注文を勝手に変えられませんか？', 'AI ができるのは、受注を探す・見る・状態を進める・出荷の情報を入れることだけです。注文を消す・金額や明細を変える・取引先を承認することはできません。読むだけの設定にもでき、AI の操作はすべて記録に残ります。'),
        ),
    ),
    'ocr' => array(
        'no' => 3,
        'app' => 'ef52a62e1c6bbe7a',
        'product' => 'Kurage OCR Work',
        'short' => 'AI-OCR・手書きFAXの受注登録',
        // 実測（2026-12-03 Keyword Planner）: ai ocr 8,100（競合高）・手書き データ化 390・手書き ocr 390・fax ocr 170・注文書 ocr 70
        'title' => 'AI-OCRを2日で作る｜手書きFAX・注文書を読んで受注登録、手書きのデータ化、ソースコード付き10万円（愛知県）',
        'h1' => 'AI-OCRを、2日で御社に。手書きの FAX と注文書を AI が読んで、受注に登録する',
        'desc' => '手書きのFAXや注文書の画像・PDFをAIが読み、注文番号・発注者・納期・明細を取り出して受注に登録するAI-OCRを、1日4時間×2日・税別10万円で、御社の書類に合わせてバイブコーディングで開発します。Kurage OCR Work のソースコード一式付き。書類を社外に出さず、御社のマシンで動きます。愛知県内の会社さま向け。',
        'lead' => '手書きで記入された FAX を見ながら、品番と数量を打ち込む。その手入力を、AI が書類を読んで項目に取り出し、人が確かめて登録する形に変える AI-OCR を、御社の本物の FAX と注文書で2日でつくります。見本の手書き FAX では、文字の読み取りだけだと正解との一致が33%、生成AIに画像を見せると93〜97%でした。',
        'pains' => array(
            array('手書きの FAX を、毎日打ち直している', '読みにくい手書きの数字や品番を見ながら、販売管理に入れ直している。忙しい日ほど入力が溜まり、間違いも増える。'),
            array('AI-OCR のサービスは、月額と枚数の料金が重い', 'クラウドの AI-OCR は月額と読み取り枚数で料金がかかる。FAX の枚数が多い会社ほど高くなる。'),
            array('取引先の書類を、外のサービスに送りたくない', '注文書には取引先の名前・住所・金額が書いてある。クラウドに上げずに、社内で読ませたい。'),
        ),
        'gets' => array(
            array('御社の書類に合わせる', '本物の FAX・注文書を数枚お借りして、取り出す項目（注文番号・発注者・納期・明細の列など）を御社の書類に合わせて設定します。'),
            array('読み方を比べて決める', 'OCR の部品（PaddleOCR・Tesseract など）と生成AIの使い方を切り替えて同じ書類を読み比べ、正解との一致率を見て、御社の書類に合う読み方を決めます。'),
            array('受注に登録して書き出す', '人が読み取り結果を確かめて直し、受注として登録します。登録した受注は CSV で書き出すか、基幹システムや kintone へ送れます。'),
            array('AI から読み取りを頼める状態に', 'Claude など MCP に対応した AI から、書類を読む・受注を登録する・受注の一覧を見ることができます。画面・API・MCP は同じ処理を通ります。'),
            array('ソースコード一式', 'Kurage OCR Work のソースコード一式（MIT ライセンス）をお渡しします。月額や読み取り枚数の料金はかかりません。'),
        ),
        'days' => array(
            array('1日目・4時間', '御社の書類を読ませて、読み方を決める', '御社の本物の FAX・注文書を、その場で何通りかの読み方で読ませて比べます。取り出す項目を御社の書類に合わせて設定し、いちばん合う読み方を決めます。'),
            array('2日目・4時間', '御社のマシンに入れて、受注まで流す', '御社のマシンに Kurage OCR Work を入れ、読み取り→確認→受注登録→CSV か基幹への送り出しまでを通します。AI につないで書類を読ませ、使い方と直し方をお伝えします。'),
        ),
        'need_data' => '読ませたい書類（手書きの FAX・注文書など）を数枚。画像か PDF で。できれば、その書類の正しい内容（受注として入れた結果）も。',
        'need_place' => 'Python が動く Linux のマシン（社内のPCかサーバー）。レンタルサーバーでは動きません。手書きを生成AIに読ませるなら、GPU のあるマシンか、生成AIの API。',
        'faq_place' => 'Python が動く Linux のマシン（社内のPCかサーバー）に置きます。OCR の部品を動かすため、ホームページのレンタルサーバーでは動きません。手書きの FAX を生成AIに読ませる場合は、GPU のあるマシンでローカルの生成AIを動かすか、生成AIの API を使います。マシンを持っていない場合は、ご相談のときに置き場所から決めます。',
        'video' => array('src' => 'https://kurage.exbridge.jp/pv/kocrwork-pv.mp4', 'poster' => 'https://kurage.exbridge.jp/pv/kocrwork-pv-poster.jpg', 'label' => 'Kurage OCR Work の紹介動画（約50秒）'),
        'shots_note' => '見本の書類は架空の会社のもので、手書きは手書き風のフォントで作ったものです。御社の本物の書類では、読み比べて数字を出し直します。',
        'shots' => array(
            array('assets/2days/ocr/pick.png', '書類と読み方を選ぶ', '書類の種類と、OCR の部品・生成AIの使い方を選びます。「全部で読み比べる」で、同じ書類をまとめて読み比べられます。'),
            array('assets/2days/ocr/result.png', '読み取り結果を確かめる', '手書きの FAX を PaddleOCR と生成AI（画像を直接見る）で読んだ結果。正解との一致は93%で、緑は一致、赤は不一致。登録の前に直せます。'),
            array('assets/2days/ocr/orders.png', '受注の一覧と CSV', '確かめて登録した受注の一覧。CSV で書き出して基幹に取り込むか、基幹システムや kintone へ送れます。'),
        ),
        'faq' => array(
            array('手書きの FAX も読めますか？', '読めます。文字の読み取り（OCR）だけでは手書きは苦手ですが、生成AIに画像を直接見せると、見本の手書き FAX で正解との一致が33%から93〜97%に上がりました。御社の本物の FAX で読み比べて、合う読み方を決めます。'),
            array('書類を社外に出さずに使えますか？', '使えます。OCR の部品も生成AIも、御社のマシンで動かせます。生成AIはローカルのモデルを選べるので、書類をクラウドに送らずに読めます。'),
            array('読み取りを間違えたら、どうなりますか？', '読み取った結果は、登録の前に人が確かめて直します。AI が読んだまま受注に入ることはありません。'),
        ),
    ),
    'orderdesk' => array(
        'no' => 4,
        'app' => 'ab68ca1cf490658b',
        'product' => 'Kurage Order Desk',
        'short' => '見積管理システム・案件管理',
        // 実測（2026-12-03 Keyword Planner）: 案件管理システム 320・見積管理システム 210・受注管理 エクセル 90・見積管理 70
        'title' => '見積管理システムを2日で作る｜見積から出荷まで誰待ちか分かる案件管理、AIがメールから記録、ソースコード付き10万円（愛知県）',
        'h1' => '見積管理システムを、2日で御社に。見積から出荷まで「いま誰待ちか」が分かる',
        'desc' => '見積依頼から仕入先への確認・見積・入金待ち・発注・出荷までを、案件ごとに「いま誰待ちか」と「何日止まっているか」で並べる見積管理システムを、1日4時間×2日・税別10万円で、御社と一緒にバイブコーディングで開発します。AIが届いたメールを読んで案件の記録を足します。Kurage Order Desk のソースコード一式付き。愛知県内の会社さま向け。',
        'lead' => '見積依頼のメールが十件を超えると、どれが当社の番で、どれがお客様や仕入先の返事待ちなのか、受信箱を読み返さないと分からなくなります。案件ごとに「いま誰待ちか」と「何日止まっているか」で並べる見積管理システムを、御社の段階の分け方で2日でつくります。当社では、届いたメールを Claude が読んで案件の記録を足し、毎日使っています。',
        'pains' => array(
            array('どの案件が誰の返事待ちか、受信箱を読み返している', '見積依頼・仕入先への確認・入金待ちがメールに埋もれて、どれが当社の番かが分からない。朝はまず受信箱を遡ることから始まる。'),
            array('返事待ちのつもりが、こちらで止まっていた', 'お客様の返事を待っているつもりの案件が、実は当社の番で一週間止まっていた。気づいたときには失注している。'),
            array('Excel の管理表が、更新されなくなる', '見積の管理表を作っても、忙しいと更新が後回しになり、表と実際がずれていく。'),
        ),
        'gets' => array(
            array('段階と「誰待ち」を御社に合わせる', '見積依頼→仕入先に確認→見積を送った→注文→入金待ち→発注→出荷の段階と、それぞれが当社・お客様・仕入先の誰待ちかを、御社の流れに合わせて決めます。'),
            array('いまの案件を入れる', '進行中の見積・注文を、Excel の管理表や受信箱から案件として入れます。仕入先の一覧も入れます。'),
            array('止まっている案件が赤くなるボード', '終わっていない案件が段階ごとに、止まっている日数の長い順に並び、3日以上止まっている案件は赤くなります。朝はボードを見れば、止めている案件が分かります。'),
            array('AI がメールから記録を足す状態に', 'Claude など MCP に対応した AI が、届いたメールを読んで案件を探し、無ければ作り、記録を足して段階を進めます。AI から案件を消すことはできず、AI の操作はすべて記録に残ります。'),
            array('ソースコード一式', 'Kurage Order Desk のソースコード一式（MIT ライセンス）をお渡しします。月額の利用料はかかりません。'),
        ),
        'days' => array(
            array('1日目・4時間', '段階を決めて、いまの案件を入れる', '御社の見積から出荷までの流れを伺い、段階と「誰待ち」を決めます。その場で AI に取り込みの仕組みを書かせ、Excel の管理表や受信箱から、進行中の案件と仕入先を入れます。'),
            array('2日目・4時間', '置き場所に入れて、AI にメールを読ませる', '御社のサーバーに Kurage Order Desk を入れ、ボードで止まっている案件を確かめます。AI につないで、実際に届いたメールから案件の記録を足し、使い方と直し方をお伝えします。'),
        ),
        'need_data' => '進行中の見積・注文の一覧（Excel の管理表があればそれ。無ければ受信箱の見積依頼のメール）と、仕入先の一覧。',
        'video' => array('src' => 'https://kurage.exbridge.jp/videos/d5aa1248ed92bce3.mp4', 'poster' => 'https://kurage.exbridge.jp/thumbs/d5aa1248ed92bce3.jpg', 'label' => 'Kurage Order Desk の紹介動画（ショート・約40秒）', 'portrait' => true),
        'shots_note' => '架空の会社「くらげ商事」（工具・消耗品の卸）の案件と仕入先のデータです。',
        'shots' => array(
            array('assets/2days/orderdesk/board.png', 'ボード', '終わっていない案件が段階ごとの列に、止まっている日数の長い順に並びます。3日以上止まっている案件は赤くなります。'),
            array('assets/2days/orderdesk/case.png', '案件の画面と記録', '段階・誰待ち・最後の記録から何日・期日・お客様・合計・次にやること・仕入先・明細と、時刻つきの記録。'),
            array('assets/2days/orderdesk/mcplogs.png', 'AIの操作記録', 'AI が届いたメールを読み、案件を探し、作り、記録を足し、段階を変えた流れ。AI のしたことは、すべてここに残ります。'),
        ),
        'faq' => array(
            array('メールの送受信もできますか？', 'できません。Kurage Order Desk は、案件がいまどこで止まっているかを追うためのシステムです。届いたメールは、人が記録に貼るか、MCP に対応した AI が読んで記録します。'),
            array('見積書や請求書も作れますか？', '作れません。書類は、お使いの見積書・請求書のシステムで作ってください。見積書を作る仕組みを足す場合は、8時間を超えることが多いので事前にお見積りします。'),
            array('AI に案件を消されたり、金額を変えられたりしませんか？', 'AI から案件を消すことはできません。AI がしたことは案件の記録と「AIの操作記録」にすべて残り、AI が入れる金額はメールや注文に書かれた数字だけにするよう指示しています。'),
        ),
    ),
    'aimom' => array(
        'no' => 5,
        'app' => 'cd1eda3248c87920',
        'product' => 'Kurage AI MOM',
        'short' => 'AI議事録・文字起こし',
        // 実測（2026-12-03 Keyword Planner）: 議事録 ai 6,600・ai 議事録 5,400・議事録 文字起こし 1,900・議事録 作成 ai 1,600・会議 文字起こし 1,000（どれも競合高）
        'no_demo' => true,
        'title' => 'AI議事録を2日で作る｜会議の録音を社外に出さずに文字起こし・議事録作成、ソースコード付き10万円（愛知県）',
        'h1' => 'AI議事録を、2日で御社に。会議の録音を社外に出さずに、文字起こしと議事録の下書きまで',
        'desc' => '会議の録音を自社のマシンで文字起こしし、AIが議事録の下書き（概要・決定事項・ToDo・課題・次回）を作り、人が承認したものだけを確定議事録にするAI議事録を、1日4時間×2日・税別10万円で、御社と一緒にバイブコーディングで開発します。録音をクラウドに上げません。Kurage AI MOM のソースコード一式付き。愛知県内の会社さま向け。',
        'lead' => '会議のあと、録音を聞き直して議事録を書くのに、会議と同じくらい時間がかかる。クラウドの AI 議事録は便利でも、録音を外に出せない会社もあります。録音を御社のマシンの中で文字起こしし、AI が議事録の下書きを作り、人が全文と見比べて承認したものだけを確定議事録にする AI 議事録を、2日でつくります。確定した議事録は、Claude などの AI からの調べもの先にもなります。',
        'pains' => array(
            array('議事録を書くのに、会議と同じくらい時間がかかる', '録音を聞き直し、決まったことと宿題を書き出す。担当者の残業になり、議事録が出るのは数日後になる。'),
            array('録音を、クラウドのサービスに上げられない', '取引先の名前や金額、人事の話が入った録音を、外のサービスに上げることは社内の決まりでできない。'),
            array('前の会議で何が決まったか、すぐに探せない', '議事録がファイルやメールに散らばり、「先月の定例で決まったことは？」に答えるのに時間がかかる。'),
        ),
        'gets' => array(
            array('御社のマシンで文字起こし', '御社のマシンに文字起こしの部品（whisper.cpp）を入れ、ICレコーダーやスマホの録音を、外に出さずに文字にします。'),
            array('議事録の形を御社に合わせる', '概要・決定事項・ToDo・課題・次回の書き方を、御社の議事録の形に合わせます。AI の下書きは、人が全文と見比べて承認するまで確定しません。'),
            array('AI の置き場所を決める', '下書きを作る AI を、御社のマシンで動かすローカルの生成AI か、生成AIの API か、使わない（手で書く）かから決めます。'),
            array('AI から議事録を調べられる状態に', 'Claude など MCP に対応した AI から、確定した議事録を調べられます。「先月の定例で決まったことは？」に、御社の議事録を根拠に答えます。未承認の下書きは AI に出ません。'),
            array('ソースコード一式', 'Kurage AI MOM のソースコード一式（MIT ライセンス）をお渡しします。月額や録音の時間ごとの料金はかかりません。'),
        ),
        'days' => array(
            array('1日目・4時間', '御社の録音で、文字起こしと下書きを試す', '御社のマシンに文字起こしの部品を入れ、実際の会議の録音を読ませて、かかる時間と仕上がりを確かめます。議事録の形と、下書きを作る AI の置き場所を決めます。'),
            array('2日目・4時間', '承認の流れを決めて、AI から調べられるようにする', '誰が承認して確定するかの流れを決め、印刷と Markdown での出し方を合わせます。AI につないで、確定した議事録を調べさせ、使い方と直し方をお伝えします。'),
        ),
        'need_data' => '実際の会議の録音を1〜2本（wav・mp3・m4a など）と、いまお使いの議事録のひな形があればそれも。',
        'need_place' => '文字起こしの部品（whisper.cpp）が動く Linux のマシン（社内のPCかサーバー）。レンタルサーバーでは動きません。下書きをローカルの生成AIで作るなら、GPU のあるマシンか、生成AIの API。',
        'faq_place' => '文字起こしの部品（whisper.cpp）が動く Linux のマシン（社内のPCかサーバー）に置きます。ホームページのレンタルサーバーでは動きません。下書きを作る AI は、GPU のあるマシンで動かすローカルの生成AI、生成AIの API、使わない（手で書く）の3つから選べます。マシンを持っていない場合は、ご相談のときに置き場所から決めます。',
        'shots_note' => '見本の会議（24秒の録音）のデータです。',
        'shots' => array(
            array('assets/2days/aimom/new.png', '録音をアップロード', '会議名・開催日・出席者と、ICレコーダーやスマホの録音ファイルを入れます。音声はこのマシンの whisper.cpp で文字起こしされ、外に送られません。'),
            array('assets/2days/aimom/meeting.png', 'AI の議事録の下書き', 'AI が録音から作った概要・決定事項・課題・ToDo の下書き。人が全文と見比べて直し、「承認して確定」を押すまで確定しません。'),
            array('assets/2days/aimom/meeting2.png', '文字起こしの全文（原本）', '時刻つきの文字起こしの全文。下書きを確かめる原本で、話者名を足すなどの直しもできます。'),
        ),
        'faq' => array(
            array('録音は社外に出ませんか？', '出ません。文字起こしは御社のマシンの中の whisper.cpp で行い、下書きを作る AI もローカルの生成AIを選べます。生成AIの API を使う場合は、文字起こしした文字だけをその API に送ります。'),
            array('文字起こしにどのくらい時間がかかりますか？', 'マシンの性能と録音の長さで変わります。当社の実測では、同じ24秒の録音でも、サーバーの状況により17.7〜93.0秒とばらつきました。1日目に御社のマシンと録音で実際に測ります。'),
            array('話している人を分けられますか？', '文字起こしの部品（Whisper）は話者を分けません。全文に話者名を書き足す直しはできます。話者を自動で分ける仕組みを足す場合は、8時間を超えることが多いので事前にお見積りします。'),
        ),
    ),
    'chatbot' => array(
        'no' => 6,
        'app' => '224e141f77bd07a8',
        'product' => 'Kurage Light ChatBot',
        'short' => 'AIチャットボット・社内FAQ',
        // 実測（2026-12-03 Keyword Planner）: チャットボット 18,100・ai チャットボット 4,400・チャットボット 導入 260・社内 チャットボット 170・社内 faq 140
        'title' => 'AIチャットボットを2日で作る｜社内FAQ・お客様のよくある質問に資料から答える、ソースコード付き10万円（愛知県）',
        'h1' => 'AIチャットボットを、2日で御社に。社内の規程やお客様のよくある質問に、御社の資料から答える',
        'desc' => '御社の規程・手順書・FAQ の資料に基づいて答える AI チャットボットを、1日4時間×2日・税別10万円で、御社と一緒にバイブコーディングで開発します。社内向けにも、お客様向けにも。AI が質問の記録から答えられていない質問を探し、資料の下書きを作ります。Kurage Light ChatBot のソースコード一式付き。愛知県内の会社さま向け。',
        'lead' => '「有給の申請はどうする？」「この商品は返品できる？」。同じ質問に、担当者が何度も答えていませんか。御社の規程・手順書・FAQ を資料として置き、その内容に基づいて答える AI チャットボットを、2日でつくります。答えの下には参照した資料が出ます。Claude などの AI が質問の記録から答えられていない質問を探して、資料に足す下書きを作るところまで用意します。',
        'pains' => array(
            array('同じ質問に、何度も答えている', '社内の手続きや、お客様からのよくある質問に、担当者が毎回答えている。担当者が休むと止まる。'),
            array('チャットボットを入れても、答えが育たない', 'FAQ を最初に入れたきりで、答えられない質問が増えていく。どの質問に答えられていないのかも分からない。'),
            array('社内の資料を、外の AI サービスに入れたくない', '規程や手順書を、そのままクラウドのチャットサービスに上げるのは避けたい。自社のサイトに置いて管理したい。'),
        ),
        'gets' => array(
            array('御社の資料を知識にする', '規程・手順書・FAQ・商品の説明などを、チャットボットが読む資料（Markdown）に整えて置きます。Word や PDF の資料からも、AI に書き起こさせます。'),
            array('社内向けか、お客様向けか', '合言葉で社内だけに出すか、ホームページでお客様に公開するかを決め、名前・あいさつ・質問例のボタン・答え方を御社に合わせます。'),
            array('使いすぎの歯止めを決める', '1時間あたりの質問の回数、1日の上限を決めて、AI の利用料が膨らまないようにします。'),
            array('AI が資料を育てる状態に', 'Claude など MCP に対応した AI が、質問の記録から答えられていない質問を探し、資料に足す下書きを作ります。下書きは人が確かめてから答えに使われ、AI が資料を直接書き換えることはありません。'),
            array('ソースコード一式', 'Kurage Light ChatBot のソースコード一式（MIT ライセンス）をお渡しします。月額の利用料はかかりません（AI の利用料は別です）。'),
        ),
        'days' => array(
            array('1日目・4時間', '御社の資料を知識にして、答えを試す', '御社の規程・手順書・FAQ をお借りして、その場で AI にチャットボットの資料へ書き起こさせます。よく聞かれる質問を実際に入れて、答えと参照した資料を確かめ、足りない資料を足します。'),
            array('2日目・4時間', '置き場所に入れて、AI に資料を育てさせる', '御社のサーバーかホームページに置き、社内向けかお客様向けかの設定と、使いすぎの歯止めを決めます。AI につないで、質問の記録から資料の下書きを作らせる流れを、実際に通してお伝えします。'),
        ),
        'need_data' => '答えてほしい内容の資料（規程・手順書・FAQ・商品の説明など。Word・Excel・PDF でかまいません）と、よく聞かれる質問の例。',
        'video' => array('src' => 'https://kurage.exbridge.jp/pv/klchatbot-pv-46s.mp4', 'poster' => 'https://kurage.exbridge.jp/pv/klchatbot-pv-poster.jpg', 'label' => 'Kurage Light ChatBot の紹介動画（約46秒）'),
        'shots_note' => '当社の商品カタログと販売代理店の制度を資料にした、公開デモです。',
        'shots' => array(
            array('assets/2days/chatbot/top.png', 'チャットの画面', 'あいさつと質問例のボタン。社内向けなら合言葉で入る画面に、お客様向けならホームページに置けます。'),
            array('assets/2days/chatbot/answer.png', '資料に基づく答え', '置いた資料の内容に基づいて答え、答えの下に参照した資料が出ます。資料に無いことは「資料にありません」と答えます。'),
        ),
        'faq' => array(
            array('資料に無いことを聞かれたら、どうなりますか？', '「資料にありません」と答え、作り話はしないように指示しています。答えられなかった質問は記録に残るので、AI に探させて資料に足す下書きを作れます。'),
            array('どの AI を使いますか？', 'OpenAI 互換の API を持つ生成AI なら選べます（DeepSeek・OpenAI など）。GPU のあるマシンで動かすローカルの生成AI も使えます。2日間のうちに、御社の資料と予算に合わせて決めます。'),
            array('AI に資料を勝手に書き換えられませんか？', 'AI ができるのは、資料を読む・探す、質問の記録を見る、資料の下書きを置く、だけです。下書きは人が確かめて資料に移すまで答えに使われず、AI が資料を直接書き換える・消すことはできません。'),
        ),
    ),
    'kintai' => array(
        'no' => 7,
        'app' => 'f0f56c6e4da881be',
        'product' => 'Kurage Kintai',
        'short' => '勤怠管理システム・顔認証タイムカード',
        // 実測（2026-12-03 Keyword Planner）: 勤怠管理システム 8,100・勤怠管理 9,900・タイムカード アプリ 4,400・顔認証 タイムカード 210・顔認証 勤怠管理 90
        'no_demo' => true,
        'title' => '勤怠管理システムを2日で作る｜顔認証のタイムカードで打刻、AIで打刻漏れ・残業を確認、ソースコード付き10万円（愛知県）',
        'h1' => '勤怠管理システムを、2日で御社に。タブレット1台を顔認証のタイムカードにする',
        'desc' => '入口のタブレットで顔認証の打刻、丸めない勤怠の台帳、月の集計、給与ソフト向けの CSV までの勤怠管理システムを、1日4時間×2日・税別10万円で、御社と一緒にバイブコーディングで開発します。AI が打刻漏れ・長い残業・遅刻を洗い出します。Kurage Kintai のソースコード一式付き。愛知県内の会社さま向け。',
        'lead' => '紙のタイムカードを月末に集計し、打刻漏れを一人ずつ確かめて、給与ソフトに打ち直す。その手間を、入口のタブレットで顔認証の打刻、丸めない台帳、月の集計、給与ソフト向けの CSV に置き換える勤怠管理システムを、御社の就業ルールで2日でつくります。給与の締めの前には、Claude などの AI が打刻漏れや長い残業を洗い出します。',
        'pains' => array(
            array('月末のタイムカードの集計に、半日かかる', '紙のタイムカードを1枚ずつ見て、労働時間と残業を電卓で出し、給与ソフトに打ち直している。'),
            array('打刻漏れと代理の打刻が分からない', '退勤の打刻を忘れた日を月末に本人に聞き直す。誰かが代わりに押していても気づけない。'),
            array('勤怠のクラウドは、1人いくらの月額が重い', '人数が増えるほど月額が増える。パート・アルバイトまで入れると、勤怠だけでかなりの金額になる。'),
        ),
        'gets' => array(
            array('タブレットを顔認証のタイムカードに', '入口のタブレットやPCのブラウザで、顔認証で出勤・退勤・休憩を打刻します。顔が合わないときは名前のタップでも打刻でき、写真が証拠として残ります。'),
            array('御社の就業ルールに合わせる', '始業・終業の時刻、所定の労働時間、残業と遅刻の数え方を御社に合わせます。打刻は丸めずにそのまま記録し、直したことはすべて監査ログに残ります。'),
            array('給与ソフトに渡す CSV', '月の集計（出勤日数・労働時間・残業・遅刻）と、お使いの給与ソフトに取り込める形の CSV を出します。'),
            array('AI が打刻漏れ・残業を洗い出す状態に', 'Claude など MCP に対応した AI が、月の集計と打刻漏れ・長い残業・遅刻を読みます。AI は読むだけで、打刻を直すことはできません。顔の特徴データは AI に渡しません。'),
            array('ソースコード一式', 'Kurage Kintai のソースコード一式（MIT ライセンス）をお渡しします。人数が増えても月額はかかりません。'),
        ),
        'days' => array(
            array('1日目・4時間', '就業ルールを決めて、社員と顔を登録する', '御社の始業・終業・残業の数え方を伺って設定し、社員の一覧を取り込みます。本人の同意を記録して顔を登録し、実際にタブレットで打刻してみます。'),
            array('2日目・4時間', '集計と CSV を合わせて、AI に確かめさせる', '月の集計と給与ソフト向けの CSV を、お使いの給与ソフトに合わせます。AI につないで、打刻漏れや長い残業を洗い出させ、使い方と直し方をお伝えします。'),
        ),
        'need_data' => '社員の一覧（氏名・社員コード）と、始業・終業・残業の決まり、お使いの給与ソフトの取り込みの形（CSV の見本があればそれ）。',
        'need_place' => 'ホームページのレンタルサーバー（PHP・HTTPS が使えるもの）か、いまお使いのサーバーと、入口に置くカメラ付きのタブレットか PC。顔認証のカメラは HTTPS でないと動きません。',
        'shots_note' => 'デモの社員「デモ太郎」「デモ花子」のデータです。顔の登録は本人の同意を記録してから行います。',
        'shots' => array(
            array('assets/2days/kintai/emp.png', '社員と顔の登録', '社員ごとに顔を登録したかと、同意の日付が分かります。顔の登録を消すこともできます。顔を登録しなくても名前のタップで打刻できます。'),
            array('assets/2days/kintai/ledger.png', '勤怠の台帳', 'その日の打刻を丸めずにそのまま並べます。打刻の追加や削除は管理者だけができ、すべて監査ログに残ります。'),
            array('assets/2days/kintai/month.png', '月の集計と給与ソフト向けの CSV', '社員ごとの出勤日数・労働時間・残業・遅刻。給与ソフトに取り込む CSV をここから出します。'),
            array('assets/2days/kintai/audit.png', '監査ログ', '打刻の追加・削除、顔の登録、CSV の書き出し、AI の呼び出しなどが、誰がいつしたかと一緒に残ります。'),
        ),
        'faq' => array(
            array('顔の写真や特徴データは、どう扱いますか？', '顔の特徴データは個人を識別する情報として扱い、登録のときに本人の同意を記録し、消すこともできます。データは御社のサーバーの中に置き、AI には渡しません。'),
            array('顔が合わないときは、打刻できませんか？', '顔が合わないときは、名前のタップで打刻できます。その場合も写真が証拠として残るので、あとから確かめられます。'),
            array('AI に打刻を直されたりしませんか？', 'AI は読むだけです。打刻の追加・修正・削除はできず、勤怠の台帳を直すのは管理者だけです。AI の呼び出しも監査ログに残ります。'),
        ),
    ),
    'crm' => array(
        'no' => 8,
        'app' => 'f6fab083d826739f',
        'product' => 'Kurage CRM Agent',
        'short' => '顧客管理システム・営業日報CRM',
        // 実測（2026-12-03 Keyword Planner）: 顧客管理システム 1,600・crm システム 1,300・営業日報 720・商談管理 90・crm 中小企業 90
        'no_demo' => true,
        'title' => '顧客管理システムを2日で作る｜営業日報を書くだけでAIが顧客・商談を記録するCRM、ソースコード付き10万円（愛知県）',
        'h1' => '顧客管理システムを、2日で御社に。営業は日報を書くだけで、AI が顧客・商談・活動を起票する',
        'desc' => '営業が日報を書くだけで、AI が顧客・商談・活動の下書きを作り、人が承認して台帳に入れる顧客管理システム（CRM）を、1日4時間×2日・税別10万円で、御社と一緒にバイブコーディングで開発します。期日を過ぎた商談も AI が探します。Kurage CRM Agent のソースコード一式付き。愛知県内の会社さま向け。',
        'lead' => 'CRM を入れたのに、営業が入力しない。日報は書くのに、顧客や商談の記録には残らない。その手間を、営業が普段どおり日報を書くだけで、AI が会社・商談・活動の下書きを作り、人が承認すると台帳に入る形に変える顧客管理システムを、御社の商談の段階で2日でつくります。Claude などの AI から、期日を過ぎた商談を探したり、日報を出したりもできます。',
        'pains' => array(
            array('CRM を入れたが、営業が入力しない', '顧客・商談・活動を画面に打ち込むのが手間で、入力が続かない。結局、日報と Excel に戻ってしまう。'),
            array('誰がどの商談を、どこまで進めたか分からない', '日報は書かれていても、商談ごとの状況はまとまっていない。担当者に聞かないと、次に何をするか分からない。'),
            array('AI に任せると、勝手に書き換えられそうで怖い', '日報を AI に読ませたいが、間違った金額や会社名がそのまま台帳に入るのは困る。'),
        ),
        'gets' => array(
            array('商談の段階と活動の種類を御社に合わせる', '新規・提案中・受注・失注などの商談の段階と、訪問・電話・メールなどの活動の種類を、御社の営業の流れに合わせます。'),
            array('いまの顧客・商談を入れる', 'Excel の顧客台帳や名刺の一覧から、会社と進行中の商談を取り込みます。'),
            array('日報から下書き、人が承認', '営業が日報を書くと、AI が会社・商談・活動の下書きを作ります。金額・日付・既存の会社との照合はプログラムが確かめ、人が承認したものだけが台帳に入ります。'),
            array('AI から台帳を調べられる状態に', 'Claude など MCP に対応した AI から、期日を過ぎた商談や最後の活動を調べ、日報を出せます。AI は下書きの承認も、台帳の書き換えもできません。'),
            array('ソースコード一式', 'Kurage CRM Agent のソースコード一式（MIT ライセンス）をお渡しします。1人いくらの月額はかかりません（AI の利用料は別です）。'),
        ),
        'days' => array(
            array('1日目・4時間', '商談の段階を決めて、いまの顧客を入れる', '御社の営業の流れを伺い、商談の段階と活動の種類を決めます。その場で AI に取り込みの仕組みを書かせ、Excel の顧客台帳から会社と商談を入れます。'),
            array('2日目・4時間', '日報を流して、承認と AI の窓口を通す', '御社のサーバーに置き、実際の日報を何通か流して、下書き→承認→台帳の流れを確かめます。AI につないで、期日を過ぎた商談を探させ、使い方と直し方をお伝えします。'),
        ),
        'need_data' => '顧客・商談の一覧（Excel の顧客台帳や名刺の一覧など）と、実際の営業日報を数通。商談の段階の決まりがあればそれも。',
        'shots_note' => '公開デモで、日報を1通出して承認した流れです。会社名は架空です。',
        'shots' => array(
            array('assets/2days/crm/queue.png', '日報から AI が起票した下書き', '日報1通から、新しい会社・商談（金額と次にやること・期日）・活動の下書きができ、承認待ちになります。承認するまで台帳には入りません。'),
            array('assets/2days/crm/kanban.png', '商談のかんばん', '承認した商談が、段階ごとの列に並びます。金額と次にやること・期日が一目で分かります。'),
            array('assets/2days/crm/history.png', '日報の履歴と監査ログ', 'AI ができるのは下書きを作ることだけで、台帳への反映はすべて人の承認として記録されます。'),
        ),
        'faq' => array(
            array('日報を読む AI は、どれを使いますか？', 'OpenAI 互換の API を持つ生成AI なら選べます（DeepSeek・OpenAI など）。GPU のあるマシンで動かすローカルの生成AI も使えます。日報を外に出したくない場合は、ローカルの生成AI を選びます。'),
            array('AI が間違えた金額や会社名を入れたら？', 'AI が作るのは下書きだけです。金額・日付・既存の会社との照合はプログラムが確かめ直し、人が承認したものだけが台帳に入ります。間違っていれば承認せずに却下できます。'),
            array('メールやチャットの日報も取り込めますか？', '取り込めます。日報を受け取る口（API）があるので、メールの転送やチャットから日報を送る仕組みを足せます。8時間を超えそうな場合は、事前にお見積りします。'),
        ),
    ),
);

$by = array(); foreach (kapp_apps_published() as $a) { $by[$a['id']] = $a; }

/** 一緒につくる人と、土台のシステム（exbridge.jp/vibeblog/ の右上のプロフィール欄と同じ形・2026-12-03 ユーザー指示） */
function kapp_2d_author($ref) {
    $r = rawurlencode($ref);
    return '<aside class="d2-author" aria-label="一緒につくるエンジニア"><div class="d2-acards">'
        . '<a class="d2-acard" href="https://x.com/xb_bittensor" target="_blank" rel="noopener"><img src="https://kurage.exbridge.jp/images/bittensorman.webp" width="400" height="400" alt="BittensorMan（小嶋 篤）のアイコン" loading="eager"><span class="d2-arole">一緒につくるエンジニア</span><b>小嶋 篤</b><span class="d2-asub">BittensorMan ・ @xb_bittensor</span></a>'
        . '<a class="d2-acard" href="https://kappstore.exbridge.jp/#ref=' . $r . '-author"><img class="d2-akg" src="https://kurage.exbridge.jp/images/kurage-mascot-cutout-300.webp" width="300" height="339" alt="Kurage のマスコットキャラクター" loading="eager"><span class="d2-arole">土台にするシステム</span><b>Kurage</b><span class="d2-asub">Kurage App Store</span></a>'
        . '</div><p class="d2-abio">株式会社エクスブリッジ代表取締役。1995年から業務システムを作り、いまは名古屋で、AIを使って中小企業の業務システムを開発しています。当社の業務も、毎日 AI と一緒に回しています。</p>'
        . '<a class="d2-alink" href="https://kurage.exbridge.jp/#ref=' . $r . '-author">プロフィールと開発しているシステム<span>→</span></a>'
        . '<a class="d2-alink" href="https://exbridge.jp/profile.html#ref=' . $r . '-author">運営：株式会社エクスブリッジ（名古屋・2004年設立）<span>→</span></a></aside>';
}

/**
 * 国会議員がフォローする X 公式アカウントの欄（exbridge.jp/vibeblog/・kurage.exbridge.jp と同じ・2026-12-03 ユーザー指示）。
 * 数字は手で書かない。人数と顔は kfollowers/social.json（同じ heteml の exbridge_jp）、フォロワー数は xb_stats_cache.json から毎回読む。
 */
function kapp_2d_social($ref) {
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
       . '<p>一緒につくるエンジニア BittensorMan の X 公式アカウント <a href="https://x.com/xb_bittensor" target="_blank" rel="noopener">@xb_bittensor</a> は、2010年から運用し、'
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
.d2-note{font-size:13px;color:var(--abyss-soft);line-height:1.8}
@media(max-width:520px){.d2-hero{padding:20px 16px}.d2-tbl th{width:38%}.d2-tbl th,.d2-tbl td{padding:9px 10px}}
</style>
CSS;

$ld_org = array('@type' => 'Organization', 'name' => '株式会社エクスブリッジ', 'url' => 'https://exbridge.jp/',
    'address' => array('@type' => 'PostalAddress', 'addressRegion' => '愛知県', 'addressLocality' => '名古屋市瑞穂区', 'streetAddress' => '内浜町34-9 305'));

if ($e === '') {
    // ---- シリーズの一覧 ----
    $title = 'AI業務システムを2日で作る｜経営者向け・ソースコード付き10万円（愛知県）｜Kurage App Store';
    $canonical = $BASE . KAPP_2D_SLUG;
    $ld = array(
        array('@context' => 'https://schema.org', '@type' => 'CollectionPage', 'name' => $title, 'url' => $canonical, 'description' => $series_desc, 'inLanguage' => 'ja', 'publisher' => $ld_org),
        array('@context' => 'https://schema.org', '@type' => 'ItemList', 'name' => $series_name, 'numberOfItems' => count($EPISODES),
              'itemListElement' => array_values(array_map(function ($k, $x) use ($BASE) { return array('@type' => 'ListItem', 'position' => $x['no'], 'name' => $x['title'], 'url' => $BASE . KAPP_2D_SLUG . '-' . $k); }, array_keys($EPISODES), $EPISODES))),
    );
    // OGP は scripts/make_2days_ogp.py で作る。作り直したら URL も変わるように（X は同じ URL のカードを覚えて古いまま出す）
    kapp_head($title, $series_desc, $canonical, false, json_encode($ld, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES), $BASE . 'assets/og/ai-2days.png?v=' . (int)@filemtime(__DIR__ . '/assets/og/ai-2days.png'));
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
        <span class="d2-kicker" style="margin-bottom:6px">第<?php echo (int)$x['no']; ?>弾・<?php echo kapp_h($x['short']); ?></span>
        <h3><?php echo kapp_h($x['h1']); ?></h3>
        <p><?php echo kapp_h($x['product']); ?> のソースコード付き</p>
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
    <h2>続けて頼みたいときは</h2>
    <p style="font-size:14.5px;line-height:1.9">2日で作ったあと、ほかの業務もシステムにしたい、毎月相談したいという場合は、<a href="https://exbridge.jp/ai-it-komon.html#ref=kapp-<?php echo KAPP_2D_SLUG; ?>">AI-IT顧問（月16時間・税別16万円）</a>をご用意しています。</p>
  </section>
</main>
    <?php
    echo kapp_2d_social('kapp-' . KAPP_2D_SLUG);
    kapp_footer();
    exit;
}

// ---- 各回のページ ----
$x = $EPISODES[$e];
$app = isset($by[$x['app']]) ? $by[$x['app']] : null;
$canonical = $BASE . KAPP_2D_SLUG . '-' . $e;
$kind = KAPP_2D_SLUG . '-' . $e;
$title = $x['title'] . '｜Kurage App Store';
$faq = array_merge($x['faq'], array(
    array('バイブコーディングで開発するとは、どういうことですか？', 'AI に指示を出してプログラムを書かせ、動く画面を見ながらその場で直していく開発のしかたです。このシリーズでは、エンジニアが御社と一緒に画面を見ながら AI に指示を出すので、仕様書を先に固めなくても、御社の業務に合った形にその場で近づけられます。どう指示してどう作ったかも、全部見ていただけます。'),
    array('2日で、本当にできるのですか？', '土台になる ' . $x['product'] . ' はすでに動く製品なので、2日間は御社のデータと業務に合わせることに使えます。2日で持ち帰っていただくものは、このページの「2日で持ち帰るもの」のとおりです。'),
    array('どこに置けますか？', isset($x['faq_place']) ? $x['faq_place'] : '御社のホームページのレンタルサーバー（PHP 8.3 が使えるもの）、いまお使いのサーバー、新しく用意する Linux のマシンのどれかです。サーバーを持っていない場合は、ご相談のときに置き場所から決めます。'),
    array('料金に含まれないものは何ですか？', 'サーバーの費用、AI の利用料（Claude などの有料プラン）、8時間を超える作業です。8時間を超える分は、事前にお見積りします。'),
    array('どの地域で受けていますか？', '愛知県内の会社さま向けです。名古屋市外は Zoom を中心に対応します。'),
));
$ld = array(
    array('@context' => 'https://schema.org', '@type' => 'Service', 'name' => $x['title'], 'serviceType' => $x['short'], 'description' => $x['desc'], 'url' => $canonical,
          'provider' => $ld_org, 'areaServed' => array('@type' => 'AdministrativeArea', 'name' => '愛知県'),
          'offers' => array('@type' => 'Offer', 'price' => '100000', 'priceCurrency' => 'JPY', 'description' => '税別。' . $PRICE_LINE . '。' . $x['product'] . ' のソースコード一式付き')),
    array('@context' => 'https://schema.org', '@type' => 'BreadcrumbList', 'itemListElement' => array(
        array('@type' => 'ListItem', 'position' => 1, 'name' => 'Kurage App Store', 'item' => $BASE),
        array('@type' => 'ListItem', 'position' => 2, 'name' => $series_name, 'item' => $BASE . KAPP_2D_SLUG),
        array('@type' => 'ListItem', 'position' => 3, 'name' => $x['short'], 'item' => $canonical))),
    array('@context' => 'https://schema.org', '@type' => 'FAQPage', 'mainEntity' => array_map(function ($qa) {
        return array('@type' => 'Question', 'name' => $qa[0], 'acceptedAnswer' => array('@type' => 'Answer', 'text' => $qa[1]));
    }, $faq)),
);
kapp_head($title, $x['desc'], $canonical, false, json_encode($ld, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES), $app && !empty($app['image']) ? $BASE . 'kapp_media/' . $app['image'] : '');
kapp_header($series_name, $logged_in, $user, $is_seller, $is_admin);
echo $css;
$demo = $app && !empty($app['demo_url']) && empty($x['no_demo']) ? $app['demo_url'] : '';   // no_demo: 公開デモに誰でも入れない製品（合言葉を出していない）
?>
<main class="wrap">
  <p style="font-size:12.5px;margin-top:12px"><a href="index.php">Kurage App Store</a> › <a href="<?php echo KAPP_2D_SLUG; ?>"><?php echo kapp_h($series_name); ?></a> › <?php echo kapp_h($x['short']); ?></p>
  <section class="d2-hero d2-ha"><div class="d2-hm">
    <span class="d2-kicker"><?php echo kapp_h($series_name); ?>・第<?php echo (int)$x['no']; ?>弾</span>
    <h1><a href="<?php echo kapp_h($kind); ?>" style="color:inherit"><?php echo kapp_h($x['h1']); ?></a></h1>
    <?php echo kapp_2d_share('Kurage App Store｜' . $x['short'] . 'を2日で', $x['desc'], $canonical, $kind); ?>
    <p class="lead"><?php echo kapp_h($x['lead']); ?></p>
    <p class="d2-vibe">2日間は、エンジニアが<b>バイブコーディング</b>で開発します。<?php echo kapp_h($x['product']); ?> を土台に、AI に指示を出しながら、動く画面を御社と一緒に見て、その場で直していきます。</p>
    <div class="d2-price">
      <div><small>時間</small><b>1日4時間×2日</b><small>計8時間</small></div>
      <div><small>料金</small><b>100,000円</b><small>税別・<?php echo kapp_h($x['product']); ?> のソースコード付き</small></div>
      <div><small>対象</small><b>愛知県内</b><small>名古屋市外は Zoom を中心に</small></div>
    </div>
    <div class="d2-cta">
      <a class="main" href="<?php echo kapp_h($CONTACT . '#ref=kapp-' . $kind); ?>">相談する</a>
      <?php if ($demo !== ''): ?><a class="sub" href="<?php echo kapp_h($demo . '#ref=kapp-' . $kind); ?>">デモを触る</a><?php endif; ?>
      <a class="sub" href="<?php echo kapp_h('app.php?id=' . $x['app'] . '#ref=kapp-' . $kind); ?>"><?php echo kapp_h($x['product']); ?> の製品ページ</a>
    </div>
    </div>
    <?php echo kapp_2d_author('kapp-' . $kind); ?>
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
    <h2>2日で持ち帰るもの</h2>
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

  <section class="d2-sec">
    <h2>2日間の進め方</h2>
    <p style="font-size:14.5px;line-height:1.9;margin:0 0 12px">仕様書を先に固めるのではなく、バイブコーディングで開発します。AI に作らせた画面を御社のデータで動かし、「ここはこうしたい」をその場で AI に直させる、をくり返します。</p>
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
      <div class="d2-card"><h3>AI のアカウント</h3><p>Claude など、MCP に対応した AI の有料プラン。御社のアカウントでつなぐので、使い方が社内に残ります。</p></div>
    </div>
  </section>

  <section class="d2-sec">
    <h2>料金</h2>
    <table class="d2-tbl">
      <tr><th>料金</th><td>100,000円（税別）</td></tr>
      <tr><th>時間</th><td>1日4時間×2日（計8時間）</td></tr>
      <tr><th>含むもの</th><td><?php echo kapp_h($x['product']); ?> のソースコード一式（MIT ライセンス）、御社のデータと業務に合わせた設定と改修、使い方と直し方のお伝え</td></tr>
      <tr><th>含まないもの</th><td>サーバーの費用、AI の利用料、8時間を超える作業（事前にお見積りします）</td></tr>
      <tr><th>対象</th><td>愛知県内の会社さま（名古屋市外は Zoom を中心に）</td></tr>
    </table>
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
      <p style="font-size:14.5px;line-height:1.9;margin:0 0 12px">2日で作ったあと、ほかの業務もシステムにしたい場合は、<a href="https://exbridge.jp/ai-it-komon.html#ref=kapp-<?php echo kapp_h($kind); ?>">AI-IT顧問（月16時間・税別16万円）</a>で続けられます。</p>
      <div class="d2-cta"><a class="main" href="<?php echo kapp_h($CONTACT . '#ref=kapp-' . $kind); ?>">相談する</a><a class="sub" href="<?php echo KAPP_2D_SLUG; ?>">シリーズの一覧へ</a></div>
    </div>
  </section>
</main>
<?php
echo kapp_2d_social('kapp-' . $kind);
kapp_footer();

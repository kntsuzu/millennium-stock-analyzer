/**
 * Demo data for the stock analysis app.
 * Uses Toyota Motor Corp (7203) as example.
 */
var DEMO_DATA = {
    stock: {
        ticker: '7203',
        name: 'トヨタ自動車',
        market: '東証プライム',
        date: '2026-02-23',
        price: 2847,
        change: +1.8,
        marketCap: '37.2兆円',
        sector: '輸送用機器',
    },

    competitors: {
        rivals: [
            { name: 'ホンダ (7267)', reason: '国内最大のライバル。二輪・四輪の総合メーカー' },
            { name: '日産自動車 (7201)', reason: '国内第3位。ルノーとのアライアンス' },
            { name: 'Stellantis (STLA)', reason: '欧州最大手。14ブランドを保有するグローバルライバル' },
        ],
        rows: [
            {
                label: '成長力 (CAGR)',
                metric: '売上/EPS成長率',
                target: '売上+8.2% / EPS+15.3%',
                rivalA: '売上+4.1% / EPS+9.7%',
                rivalB: '売上-1.2% / EPS-5.4%',
                rivalC: '売上+5.8% / EPS+11.2%',
                winner: '🏆 トヨタ — ハイブリッド需要拡大で二桁EPS成長を維持',
            },
            {
                label: '収益性 (Margin)',
                metric: '営業利益率/ROE',
                target: '営業利益率 11.2% / ROE 14.8%',
                rivalA: '営業利益率 6.8% / ROE 9.2%',
                rivalB: '営業利益率 2.1% / ROE 1.8%',
                rivalC: '営業利益率 9.5% / ROE 22.1%',
                winner: '🏆 トヨタ — 利益率はStellantisに次ぐがROE・絶対額で圧倒',
            },
            {
                label: 'バリュエーション',
                metric: 'PER/PBR/EV/EBITDA',
                target: 'PER 9.8x / PBR 1.1x',
                rivalA: 'PER 7.2x / PBR 0.6x',
                rivalB: 'PER 15.3x / PBR 0.4x',
                rivalC: 'PER 3.1x / PBR 0.5x',
                winner: '⚖️ Stellantis — 割安度ではStellantisが最安。ただし成長性を考慮するとトヨタも妥当',
            },
            {
                label: '財務健全性',
                metric: '自己資本比率/Net D·E/FCF',
                target: '自己資本比率 38.5% / FCF 2.8兆円',
                rivalA: '自己資本比率 42.1% / FCF 0.6兆円',
                rivalB: '自己資本比率 28.3% / FCF -0.2兆円',
                rivalC: '自己資本比率 34.7% / FCF 1.1兆円',
                winner: '🏆 トヨタ — FCF規模で圧倒的。金融事業含め財務基盤は業界最強',
            },
            {
                label: '資本効率',
                metric: 'ROIC/従業員1人当たり営業利益',
                target: 'ROIC 9.2% / 1人当たり658万円',
                rivalA: 'ROIC 5.1% / 1人当たり312万円',
                rivalB: 'ROIC 0.8% / 1人当たり47万円',
                rivalC: 'ROIC 12.4% / 1人当たり815万円',
                winner: '🏆 Stellantis — 効率性ではStellantisが上回るが、トヨタは安定性で優位',
            },
            {
                label: '競争優位性 (Moat)',
                metric: '特許/ブランド/NW効果',
                target: 'トヨタ生産方式 / HV特許群 / グローバルディーラー網',
                rivalA: '二輪とのシナジー / F1ブランド',
                rivalB: 'EV技術（リーフ） / ルノー連携',
                rivalC: '14ブランドの分散 / 欧州市場支配',
                winner: '🏆 トヨタ — TPS+HV特許+ブランド力で最も深い経済的堀',
            },
            {
                label: '株価パフォーマンス',
                metric: '1年/3年/5年リターン',
                target: '1Y +12% / 3Y +45% / 5Y +88%',
                rivalA: '1Y +5% / 3Y +18% / 5Y +32%',
                rivalB: '1Y -22% / 3Y -15% / 5Y -28%',
                rivalC: '1Y -8% / 3Y +25% / 5Y +52%',
                winner: '🏆 トヨタ — 全期間でリターンが最も高く、安定成長',
            },
        ],
        conclusion: 'トヨタは成長力・収益性・財務健全性・競争優位性のすべてにおいて競合を凌駕しています。Stellantisが効率性で上回る場面もありますが、総合力ではトヨタが圧倒。HV技術の蓄積とグローバルサプライチェーンの強靭さが「この銘柄に投資する必然性」を裏付けています。日産は経営再建途上であり、ホンダはEV転換の遅れがリスク。消去法ではなく、積極的に選択すべき銘柄です。',
    },

    audit: {
        financial: {
            bspl: {
                label: 'BS/PLの異常値検出',
                value: '在庫回転日数は前年比+2日の34日で安定。売掛金/売上比率も16.8%→17.1%と微増にとどまり、粉飾の兆候なし。営業CFと純利益の乖離は減価償却費によるもので健全。',
                tag: 'good',
                tagText: '異常なし',
            },
            shareholder: {
                label: '株主還元の持続性',
                value: '配当性向30%前後で安定推移。年間配当250円（利回り2.5%）に加え、過去3年で1.5兆円規模の自社株買い。FCFベースの還元余力は十分。EPS押し上げ効果は年約3%。',
                tag: 'good',
                tagText: '持続可能',
            },
        },
        macro: {
            recession: {
                label: '不況耐性',
                value: 'リーマンショック時は売上△33%、営業利益は赤字転落。コロナ時は売上△15%、営業利益△28%。自動車は景気敏感セクターであり、リセッション時の影響は避けられない。ただし復元スピードはセクター最速。',
                tag: 'warn',
                tagText: '景気敏感',
            },
            inflation: {
                label: 'プライシングパワー',
                value: '過去5年間の売上原価率は80.5%→78.2%と改善傾向。プレミアムブランド（レクサス）やHVプレミアムにより価格転嫁力あり。ただし軽自動車・新興国向けは価格競争が激しい。',
                tag: 'good',
                tagText: '転嫁可能',
            },
            interest: {
                label: '金利感応度',
                value: '金融子会社（トヨタファイナンシャルサービス）の有利子負債が大きく、金利上昇の影響を受けやすい。ただし固定金利比率が約65%で、短期的なインパクトは限定的。金利1%上昇で約800億円の利払い増。',
                tag: 'warn',
                tagText: '要注視',
            },
        },
        technical: {
            trend: {
                label: 'トレンド判定',
                value: '200日MA上方で推移中。25日/75日/200日MAはすべてゴールデンクロス状態。月足・週足・日足すべて上昇トレンド一致。',
                tag: 'good',
                tagText: '上昇トレンド',
            },
            momentum: {
                label: 'モメンタム',
                value: 'RSI(14): 58（中立〜やや強気）。MACDシグナル上で推移中。出来高は20日平均比+15%と増加傾向で機関の参入を示唆。',
                tag: 'good',
                tagText: '強気',
            },
            supply: {
                label: '需給状況',
                value: '信用倍率 2.1倍（標準的）。空売り比率は直近で低下傾向（42%→38%）。上値は軽く、踏み上げの可能性あり。',
                tag: 'good',
                tagText: '良好',
            },
        },
        risk: {
            drawdown: {
                label: '最大ドローダウン',
                value: '過去5年の最大下落幅は-38%（2020年コロナショック時）。ベータ値は0.95で市場とほぼ連動。',
                tag: 'warn',
                tagText: '要注意',
            },
            concentration: {
                label: '事業集中リスク',
                value: '北米依存度が約35%と高い。ただし日本25%、アジア20%、欧州15%と地域分散も進んでいる。車種別ではHV比率が40%超で偏りあり。',
                tag: 'warn',
                tagText: 'やや偏り',
            },
            regulation: {
                label: '規制リスク',
                value: 'EU・カリフォルニアのZEV規制強化。2035年以降のICE禁止方針。HV依存のビジネスモデルに中長期リスク。ただしBEV・FCEV・水素エンジンで全方位戦略を展開。',
                tag: 'warn',
                tagText: '中長期リスク',
            },
        },
    },

    scores: {
        items: [
            { name: '超成長性', score: 72, reason: '売上+8.2%/EPS+15.3%は優秀だが、自動車セクターの構造的成長限界あり' },
            { name: '収益性', score: 78, reason: '営業利益率11.2%は自動車業界トップクラス。TPS効果で高効率を維持' },
            { name: '財務健全性', score: 85, reason: 'FCF2.8兆円は圧倒的。金融子会社の負債を除けば実質無借金' },
            { name: '割安度', score: 70, reason: 'PER9.8x/PBR1.1xは割高ではないが、歴史的水準で見るとフェアバリュー付近' },
            { name: '経済的堀', score: 88, reason: 'TPS+HV特許群+グローバルディーラー網。自動車業界で最も深い経済的堀' },
            { name: '経営陣の質', score: 75, reason: '佐藤社長体制でEV加速。株主還元も拡大。ただしガバナンス改善の余地あり' },
            { name: 'テクニカル', score: 73, reason: '全MAゴールデンクロス。RSI58は過熱なし。上昇トレンド継続中' },
            { name: '機関投資家', score: 80, reason: '外国人持株比率30%超。バフェット効果で海外機関投資家の注目度高い' },
            { name: 'カタリスト', score: 68, reason: '次世代BEV投入計画。全固体電池の実用化目標。ただし時期未確定' },
            { name: '競合優位性', score: 82, reason: 'Phase1の通り、全項目でライバルを凌駕。総合力では業界最強' },
        ],
        confidence: 72,
    },

    verdict: {
        action: '💪 Strong Buy',
        summary: 'トヨタ自動車は成長力・収益性・財務健全性・競争優位性のすべてにおいて業界トップクラスの実力を持つ。HV依存のリスクはあるものの、全方位EV戦略により中長期的なリスクヘッジも進行中。PER10倍割れは割安と判断。',
        portfolioRatio: '15-20%',
        scenarios: {
            main: { price: '¥3,200', basis: '予想EPS 320円 × 適正PER 10.0x', label: 'メインシナリオ' },
            bull: { price: '¥3,800', basis: 'EV戦略成功時のPER re-rating 12.0x', label: 'ブルシナリオ' },
            bear: { price: '¥2,300', basis: 'リセッション + 円高 (1USD=130JPY) シナリオ', label: 'ベアシナリオ' },
        },
        risks: [
            'EUのZEV規制強化によるHVモデルの販売制限。BEV専業メーカーとの価格競争激化。',
            '米中対立の激化による中国市場でのシェア喪失。関税リスクと地政学的不確実性。',
            '急激な円高（1USD=120円以下）による海外収益の目減り。為替ヘッジの限界。',
        ],
        monitors: [
            'HV/BEV販売比率の四半期推移 — EV転換の進捗を測定',
            '営業利益率の推移 — 10%以上を維持できているか',
            '為替レート（USD/JPY） — 140円割れで利益インパクト要再計算',
        ],
    },
};

/**
 * Phase rendering module
 * Generates HTML for each analysis phase
 */
var PhaseRenderer = {
  renderStockSummary: function (stock) {
    return '<div class="stock-info">' +
      '<span class="stock-ticker">' + stock.ticker + '</span>' +
      '<span class="stock-name">' + stock.name + '</span>' +
      '<span class="badge" style="background:rgba(99,102,241,0.15);color:#818cf8;font-size:0.7rem;">' + stock.market + ' · ' + stock.sector + '</span>' +
      '</div>' +
      '<div class="stock-meta">' +
      '<div class="stock-meta-item">' +
      '<span class="stock-meta-label">株価</span>' +
      '<span class="stock-meta-value">¥' + stock.price.toLocaleString() + '</span>' +
      '</div>' +
      '<div class="stock-meta-item">' +
      '<span class="stock-meta-label">前日比</span>' +
      '<span class="stock-meta-value ' + (stock.change >= 0 ? 'stock-price-up' : 'stock-price-down') + '">' +
      (stock.change >= 0 ? '+' : '') + stock.change + '%</span>' +
      '</div>' +
      '<div class="stock-meta-item">' +
      '<span class="stock-meta-label">時価総額</span>' +
      '<span class="stock-meta-value">' + stock.marketCap + '</span>' +
      '</div>' +
      '<div class="stock-meta-item">' +
      '<span class="stock-meta-label">分析日</span>' +
      '<span class="stock-meta-value" style="color:var(--text-secondary);">' + stock.date + '</span>' +
      '</div>' +
      '</div>';
  },

  renderPhase1: function (data) {
    var rivalHeaders = data.rivals.map(function (r) {
      return '<th><div>' + r.name + '</div>' +
        '<div style="font-size:0.65rem;font-weight:400;color:var(--text-tertiary);text-transform:none;letter-spacing:0;margin-top:2px;">' + r.reason + '</div></th>';
    }).join('');

    var tableRows = data.rows.map(function (row) {
      return '<tr>' +
        '<td class="label-cell"><div>' + row.label + '</div>' +
        '<div style="font-size:0.7rem;color:var(--text-tertiary);font-weight:400;">' + row.metric + '</div></td>' +
        '<td class="target-col">' + row.target + '</td>' +
        '<td>' + row.rivalA + '</td>' +
        '<td>' + row.rivalB + '</td>' +
        '<td>' + row.rivalC + '</td>' +
        '<td class="winner-cell">' + row.winner + '</td>' +
        '</tr>';
    }).join('');

    return '<div class="comparison-section animate-slide-up">' +
      '<h2 class="section-title"><span class="section-icon">⚔️</span>Phase 1: 競合殲滅戦 — The Arena</h2>' +
      '<div class="comparison-table-wrapper glass-card"><table class="comparison-table">' +
      '<thead><tr>' +
      '<th>比較項目</th>' +
      '<th class="target-col" style="min-width:180px;"><div style="color:var(--accent-primary-light);">対象銘柄</div></th>' +
      rivalHeaders +
      '<th>勝者と理由</th>' +
      '</tr></thead>' +
      '<tbody>' + tableRows + '</tbody>' +
      '</table></div>' +
      '<div class="relative-conclusion animate-slide-up">' +
      '<h3>📋 相対的結論</h3>' +
      '<p>' + data.conclusion + '</p>' +
      '</div>' +
      '</div>';
  },

  renderPhase2: function (audit) {
    var sections = [
      { icon: '🔍', title: '財務フォレンジック', items: [audit.financial.bspl, audit.financial.shareholder] },
      { icon: '🌐', title: 'マクロ・ストレス耐性', items: [audit.macro.recession, audit.macro.inflation, audit.macro.interest] },
      { icon: '📈', title: 'テクニカル概況', items: [audit.technical.trend, audit.technical.momentum, audit.technical.supply] },
      { icon: '⚠️', title: 'リスク分析', items: [audit.risk.drawdown, audit.risk.concentration, audit.risk.regulation] },
    ];

    var cards = sections.map(function (section) {
      var itemsHtml = section.items.map(function (item) {
        return '<div class="audit-item">' +
          '<div class="audit-item-label">' + item.label +
          '<span class="audit-tag audit-tag-' + item.tag + '">' + item.tagText + '</span></div>' +
          '<div class="audit-item-value">' + item.value + '</div>' +
          '</div>';
      }).join('');

      return '<div class="audit-card animate-slide-up">' +
        '<div class="audit-card-header">' +
        '<span class="audit-card-icon">' + section.icon + '</span>' +
        '<span class="audit-card-title">' + section.title + '</span>' +
        '</div>' + itemsHtml +
        '</div>';
    }).join('');

    return '<div class="animate-slide-up">' +
      '<h2 class="section-title"><span class="section-icon">🔬</span>Phase 2: 多次元監査 — Deep Dive Audit</h2>' +
      '<div class="audit-grid">' + cards + '</div>' +
      '</div>';
  },

  renderPhase3: function (scores) {
    var totalScore = scores.items.reduce(function (sum, item) { return sum + item.score; }, 0);
    var scoreClass = ChartRenderer.getScoreClass(totalScore);
    var scoreLabel = ChartRenderer.getScoreLabel(totalScore);

    var scoreItems = scores.items.map(function (item, i) {
      var color = ChartRenderer.getScoreColor(item.score);
      return '<div class="score-item animate-slide-up" style="animation-delay:' + (i * 60) + 'ms;">' +
        '<span class="score-item-index">' + String(i + 1).padStart(2, '0') + '</span>' +
        '<span class="score-item-name">' + item.name + '</span>' +
        '<div class="score-item-bar-wrapper">' +
        '<div class="score-item-bar" data-score="' + item.score + '" style="background:linear-gradient(90deg,' + color + ',' + color + '88);"></div>' +
        '</div>' +
        '<span class="score-item-value" style="color:' + color + ';">' + item.score + '</span>' +
        '<span class="score-item-reason">' + item.reason + '</span>' +
        '</div>';
    }).join('');

    return '<div class="animate-slide-up">' +
      '<h2 class="section-title"><span class="section-icon">🏆</span>Phase 3: 1000点満点評価 — Millennium Score</h2>' +
      '<div class="scoring-layout">' +
      '<div class="score-chart-container">' +
      '<div class="total-score-display">' +
      '<div class="total-score-number" id="total-score-number">' + totalScore + '</div>' +
      '<div class="total-score-max">/ 1000 点</div>' +
      '<div class="total-score-label ' + scoreClass + '">' + scoreLabel + '</div>' +
      '</div>' +
      '<div class="radar-chart-wrapper"><canvas id="radar-chart"></canvas></div>' +
      '<div class="confidence-display">' +
      '<span class="confidence-label">データ充足度に基づく確信度：</span>' +
      '<span class="confidence-value">' + scores.confidence + '%</span>' +
      '</div>' +
      '</div>' +
      '<div class="score-items-list">' + scoreItems + '</div>' +
      '</div>' +
      '</div>';
  },

  renderPhase4: function (verdict) {
    var risksHtml = verdict.risks.map(function (risk, i) {
      return '<div class="risk-item">' +
        '<span class="risk-number">' + (i + 1) + '</span>' +
        '<span class="risk-text">' + risk + '</span></div>';
    }).join('');

    var monitorsHtml = verdict.monitors.map(function (monitor, i) {
      return '<div class="monitor-item">' +
        '<span class="monitor-number">' + (i + 1) + '</span>' +
        '<span class="monitor-text">' + monitor + '</span></div>';
    }).join('');

    return '<div class="verdict-section animate-slide-up">' +
      '<h2 class="section-title"><span class="section-icon">⚡</span>Phase 4: 最終判定 — Final Verdict</h2>' +

      '<div class="verdict-hero">' +
      '<div class="verdict-emoji">' + verdict.action.split(' ')[0] + '</div>' +
      '<div class="verdict-action">' + verdict.action + '</div>' +
      '<div class="verdict-summary">' + verdict.summary + '</div>' +
      '</div>' +

      '<div class="verdict-details-grid">' +
      '<div class="verdict-detail-card">' +
      '<div class="verdict-detail-title">推奨ポートフォリオ比率</div>' +
      '<div class="verdict-detail-value" style="color:var(--accent-primary-light);">' + verdict.portfolioRatio + '</div>' +
      '<div class="verdict-detail-desc">単一銘柄は30%以下を推奨</div>' +
      '</div>' +

      '<div class="verdict-detail-card" style="grid-column:span 2;">' +
      '<div class="verdict-detail-title">目標株価（12ヶ月）</div>' +
      '<div class="scenario-list">' +
      '<div class="scenario-item">' +
      '<span class="scenario-icon">📊</span><div>' +
      '<div class="scenario-label">' + verdict.scenarios.main.label + '</div>' +
      '<div class="scenario-price" style="color:var(--accent-primary-light);">' + verdict.scenarios.main.price + '</div>' +
      '<div class="scenario-desc">' + verdict.scenarios.main.basis + '</div></div></div>' +
      '<div class="scenario-item">' +
      '<span class="scenario-icon">🚀</span><div>' +
      '<div class="scenario-label">' + verdict.scenarios.bull.label + '</div>' +
      '<div class="scenario-price" style="color:var(--accent-emerald);">' + verdict.scenarios.bull.price + '</div>' +
      '<div class="scenario-desc">' + verdict.scenarios.bull.basis + '</div></div></div>' +
      '<div class="scenario-item">' +
      '<span class="scenario-icon">🐻</span><div>' +
      '<div class="scenario-label">' + verdict.scenarios.bear.label + '</div>' +
      '<div class="scenario-price" style="color:var(--accent-rose);">' + verdict.scenarios.bear.price + '</div>' +
      '<div class="scenario-desc">' + verdict.scenarios.bear.basis + '</div></div></div>' +
      '</div>' +
      '</div>' +
      '</div>' +

      '<div class="glass-card" style="padding:var(--spacing-xl);margin-top:var(--spacing-lg);">' +
      '<div class="verdict-detail-title" style="margin-bottom:var(--spacing-md);">⚠️ 主要リスク</div>' +
      '<div class="risk-list">' + risksHtml + '</div>' +
      '</div>' +

      '<div class="glass-card" style="padding:var(--spacing-xl);margin-top:var(--spacing-lg);">' +
      '<div class="verdict-detail-title" style="margin-bottom:var(--spacing-md);">📡 モニタリング指標</div>' +
      '<div class="monitor-list">' + monitorsHtml + '</div>' +
      '</div>' +
      '</div>';
  },
};

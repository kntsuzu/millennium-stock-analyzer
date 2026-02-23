"""
PDF Exporter — Generates a print-friendly HTML page for PDF export via window.print().
"""
import json
from datetime import datetime


def generate_print_html(stock: dict, analysis: dict) -> str:
    """
    Generate a print-friendly HTML document from the analysis data.
    Uses window.print() for PDF generation (no external dependencies needed).
    """
    total_score = sum(item['score'] for item in analysis.get('scores', {}).get('items', []))
    score_label = _get_score_label(total_score)
    score_color = _get_score_color(total_score)
    confidence = analysis.get('scores', {}).get('confidence', 0)
    verdict = analysis.get('verdict', {})
    competitors = analysis.get('competitors', {})
    audit = analysis.get('audit', {})

    # Build competitor rows HTML
    comp_rows_html = ''
    for row in competitors.get('rows', []):
        comp_rows_html += f'''<tr>
            <td class="label-cell">{row.get('label','')}<br><small>{row.get('metric','')}</small></td>
            <td class="target-cell">{row.get('target','')}</td>
            <td>{row.get('rivalA','')}</td>
            <td>{row.get('rivalB','')}</td>
            <td>{row.get('rivalC','')}</td>
            <td class="winner-cell">{row.get('winner','')}</td>
        </tr>'''

    rival_headers = ''
    for r in competitors.get('rivals', []):
        rival_headers += f'<th>{r.get("name","")}</th>'

    # Build score rows
    score_rows_html = ''
    for i, item in enumerate(analysis.get('scores', {}).get('items', [])):
        color = _get_item_color(item['score'])
        score_rows_html += f'''<tr>
            <td>{i+1}</td>
            <td>{item['name']}</td>
            <td style="color:{color};font-weight:800;">{item['score']}/100</td>
            <td>{item.get('reason','')}</td>
        </tr>'''

    # Audit sections
    audit_html = _build_audit_html(audit)

    # Risks and monitors
    risks_html = ''.join(f'<li>{r}</li>' for r in verdict.get('risks', []))
    monitors_html = ''.join(f'<li>{m}</li>' for m in verdict.get('monitors', []))

    return f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<title>銘柄分析レポート — {stock.get('ticker','')} {stock.get('name','')}</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@300;400;600;700;800&display=swap');
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{ font-family: 'Noto Sans JP', sans-serif; color: #1a1a2e; line-height: 1.6; padding: 40px; max-width: 1000px; margin: 0 auto; }}
h1 {{ font-size: 1.8rem; margin-bottom: 5px; color: #1a1a2e; }}
h2 {{ font-size: 1.2rem; color: #4f46e5; margin-top: 30px; margin-bottom: 15px; border-bottom: 2px solid #e5e7eb; padding-bottom: 5px; }}
h3 {{ font-size: 1rem; color: #6366f1; margin-top: 20px; margin-bottom: 10px; }}
.header {{ display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 30px; border-bottom: 3px solid #4f46e5; padding-bottom: 15px; }}
.header-left {{ flex: 1; }}
.header-right {{ text-align: right; }}
.ticker {{ font-size: 2rem; font-weight: 900; color: #4f46e5; }}
.meta {{ font-size: 0.85rem; color:#666; }}
.score-hero {{ text-align: center; background: #f8fafc; padding: 25px; border-radius: 12px; margin: 20px 0; }}
.score-number {{ font-size: 3rem; font-weight: 900; color: {score_color}; }}
.score-label {{ font-size: 1.1rem; font-weight: 700; color: {score_color}; margin-top: 5px; }}
table {{ width: 100%; border-collapse: collapse; margin: 15px 0; font-size: 0.8rem; }}
th, td {{ padding: 8px 10px; border: 1px solid #e5e7eb; text-align: left; vertical-align: top; }}
th {{ background: #f1f5f9; font-weight: 700; font-size: 0.75rem; color: #475569; }}
.label-cell {{ font-weight: 700; color: #4f46e5; white-space: nowrap; }}
.target-cell {{ background: #f0f0ff; }}
.winner-cell {{ color: #b45309; font-weight: 600; }}
.audit-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 15px; margin: 15px 0; }}
.audit-card {{ padding: 15px; border: 1px solid #e5e7eb; border-radius: 8px; }}
.audit-card h3 {{ margin-top: 0; }}
.audit-item {{ margin-bottom: 10px; }}
.audit-label {{ font-weight: 700; font-size: 0.8rem; color: #4f46e5; }}
.audit-value {{ font-size: 0.83rem; color: #475569; }}
.tag {{ display: inline-block; padding: 1px 6px; border-radius: 10px; font-size: 0.7rem; font-weight: 700; margin-left: 5px; }}
.tag-good {{ background: #dcfce7; color: #16a34a; }}
.tag-warn {{ background: #fef3c7; color: #d97706; }}
.tag-bad {{ background: #fee2e2; color: #dc2626; }}
.verdict {{ text-align: center; padding: 20px; background: #f8fafc; border-radius: 12px; margin: 20px 0; }}
.verdict-action {{ font-size: 1.5rem; font-weight: 900; }}
.verdict-summary {{ font-size: 0.9rem; color: #475569; max-width: 700px; margin: 10px auto; }}
.scenario {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 15px; margin: 15px 0; }}
.scenario-card {{ padding: 15px; border: 1px solid #e5e7eb; border-radius: 8px; text-align: center; }}
.scenario-price {{ font-size: 1.3rem; font-weight: 800; }}
.scenario-desc {{ font-size: 0.75rem; color: #666; }}
.footer {{ margin-top: 40px; padding-top: 15px; border-top: 1px solid #e5e7eb; font-size: 0.75rem; color: #94a3b8; text-align: center; }}
small {{ color: #94a3b8; }}
ul {{ padding-left: 20px; }}
li {{ margin-bottom: 5px; font-size: 0.85rem; }}
@media print {{
  body {{ padding: 20px; }}
  .no-print {{ display: none !important; }}
}}
</style>
</head>
<body>
<div class="no-print" style="text-align:center;margin-bottom:20px;">
  <button onclick="window.print()" style="padding:10px 30px;background:#4f46e5;color:white;border:none;border-radius:8px;font-weight:700;cursor:pointer;font-size:1rem;">
    📄 PDFとして保存 (Ctrl+P / ⌘+P)
  </button>
</div>

<div class="header">
  <div class="header-left">
    <div class="ticker">{stock.get('ticker','')} {stock.get('name','')}</div>
    <div class="meta">{stock.get('market','')} | {stock.get('sector','')} | 分析日: {stock.get('date', datetime.now().strftime('%Y-%m-%d'))}</div>
    <div class="meta">株価: ¥{stock.get('price', 0):,} | 時価総額: {stock.get('marketCap', 'N/A')}</div>
  </div>
  <div class="header-right">
    <h1>📊 銘柄分析レポート</h1>
    <div class="meta">Millennium Analyzer v2.0</div>
  </div>
</div>

<!-- Score Hero -->
<div class="score-hero">
  <div class="score-number">{total_score} / 1000</div>
  <div class="score-label">{score_label}</div>
  <div class="meta">確信度: {confidence}%</div>
</div>

<!-- Phase 1: Competitor Comparison -->
<h2>⚔️ Phase 1: 競合比較分析</h2>
<table>
  <thead><tr>
    <th>比較項目</th>
    <th class="target-cell">対象銘柄</th>
    {rival_headers}
    <th>勝者</th>
  </tr></thead>
  <tbody>{comp_rows_html}</tbody>
</table>
<p style="font-size:0.85rem;color:#475569;margin-top:10px;"><strong>📋 結論:</strong> {competitors.get('conclusion', '')}</p>

<!-- Phase 2: Audit -->
<h2>🔬 Phase 2: 多次元監査</h2>
{audit_html}

<!-- Phase 3: Scoring -->
<h2>🏆 Phase 3: 1000点満点評価</h2>
<table>
  <thead><tr><th>#</th><th>項目</th><th>スコア</th><th>根拠</th></tr></thead>
  <tbody>{score_rows_html}</tbody>
</table>

<!-- Phase 4: Verdict -->
<h2>⚡ Phase 4: 最終判定</h2>
<div class="verdict">
  <div class="verdict-action">{verdict.get('action', '')}</div>
  <div class="verdict-summary">{verdict.get('summary', '')}</div>
  <div class="meta">推奨ポートフォリオ比率: {verdict.get('portfolioRatio', 'N/A')}</div>
</div>

<h3>目標株価（12ヶ月）</h3>
<div class="scenario">
  <div class="scenario-card">
    <div class="meta">メインシナリオ</div>
    <div class="scenario-price" style="color:#4f46e5;">{verdict.get('scenarios',{}).get('main',{}).get('price','N/A')}</div>
    <div class="scenario-desc">{verdict.get('scenarios',{}).get('main',{}).get('basis','')}</div>
  </div>
  <div class="scenario-card">
    <div class="meta">ブルシナリオ</div>
    <div class="scenario-price" style="color:#16a34a;">{verdict.get('scenarios',{}).get('bull',{}).get('price','N/A')}</div>
    <div class="scenario-desc">{verdict.get('scenarios',{}).get('bull',{}).get('basis','')}</div>
  </div>
  <div class="scenario-card">
    <div class="meta">ベアシナリオ</div>
    <div class="scenario-price" style="color:#dc2626;">{verdict.get('scenarios',{}).get('bear',{}).get('price','N/A')}</div>
    <div class="scenario-desc">{verdict.get('scenarios',{}).get('bear',{}).get('basis','')}</div>
  </div>
</div>

<h3>⚠️ 主要リスク</h3>
<ul>{risks_html}</ul>

<h3>📡 モニタリング指標</h3>
<ul>{monitors_html}</ul>

<div class="footer">
  <p>⚠️ この分析はAIによる情報整理であり、投資助言ではありません。投資判断は必ずご自身の責任で行ってください。</p>
  <p>Generated by Millennium Stock Analyzer v2.0 — {datetime.now().strftime('%Y-%m-%d %H:%M')}</p>
</div>
</body>
</html>'''


def _build_audit_html(audit: dict) -> str:
    sections = [
        ('🔍 財務フォレンジック', 'financial'),
        ('🌐 マクロ・ストレス耐性', 'macro'),
        ('📈 テクニカル概況', 'technical'),
        ('⚠️ リスク分析', 'risk'),
    ]
    html = '<div class="audit-grid">'
    for title, key in sections:
        section = audit.get(key, {})
        items_html = ''
        for item_data in section.values():
            if isinstance(item_data, dict):
                tag_class = f"tag-{item_data.get('tag', 'warn')}"
                items_html += f'''<div class="audit-item">
                    <div class="audit-label">{item_data.get('label','')}
                        <span class="tag {tag_class}">{item_data.get('tagText','')}</span>
                    </div>
                    <div class="audit-value">{item_data.get('value','')}</div>
                </div>'''
        html += f'<div class="audit-card"><h3>{title}</h3>{items_html}</div>'
    html += '</div>'
    return html


def _get_score_label(total: int) -> str:
    if total >= 900: return '🏆 Legendary — 最大比率で保有推奨'
    if total >= 750: return '💪 Strong Buy — 主力銘柄候補'
    if total >= 600: return '👍 Buy — 打診買い推奨'
    if total >= 450: return '🤔 Hold/Watch — 様子見'
    return '❌ Avoid — 投資対象外'


def _get_score_color(total: int) -> str:
    if total >= 900: return '#f59e0b'
    if total >= 750: return '#10b981'
    if total >= 600: return '#06b6d4'
    if total >= 450: return '#f97316'
    return '#ef4444'


def _get_item_color(score: int) -> str:
    if score >= 90: return '#f59e0b'
    if score >= 75: return '#10b981'
    if score >= 60: return '#06b6d4'
    if score >= 45: return '#f97316'
    return '#ef4444'

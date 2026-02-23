"""
Millennium Stock Analyzer — Flask Backend
Serves the frontend and provides API endpoints for AI analysis and PDF export.
"""
import os
import json
import traceback
from datetime import datetime
from flask import Flask, request, jsonify, send_from_directory, Response

from stock_fetcher import fetch_stock_data, format_stock_context
from ai_analyzer import analyze_stock
from pdf_exporter import generate_print_html


app = Flask(__name__, static_folder='.', static_url_path='')


# ============================================================
# Static file serving
# ============================================================

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')


@app.route('/src/<path:filename>')
def serve_src(filename):
    return send_from_directory('src', filename)


# ============================================================
# API Endpoints
# ============================================================

@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    """
    Main analysis endpoint.
    Accepts: { ticker, market, date, apiKey, openaiKey (optional) }
    Returns: Full 4-Phase analysis data as JSON.
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'リクエストデータがありません'}), 400

        ticker = data.get('ticker', '').strip()
        market = data.get('market', '')
        analysis_date = data.get('date', datetime.now().strftime('%Y-%m-%d'))
        gemini_key = data.get('apiKey', '').strip()
        openai_key = data.get('openaiKey', '').strip()
        groq_key = data.get('groqKey', '').strip()

        if not ticker:
            return jsonify({'error': '銘柄コードを入力してください'}), 400

        # Extract ticker from "7203 / トヨタ自動車" format
        if '/' in ticker:
            ticker = ticker.split('/')[0].strip()

        # Step 1: Fetch real stock data
        print(f'[1/3] Fetching stock data for {ticker}...')
        stock_data = fetch_stock_data(ticker)
        stock_data['date'] = analysis_date
        if market:
            stock_data['market'] = market.replace('TSE-', '東証')

        # Step 2: Format context for AI
        stock_context = format_stock_context(stock_data)
        print(f'[2/3] Running AI analysis...')

        # Step 3: Run AI analysis (tries Gemini → OpenAI)
        analysis = analyze_stock(
            stock_context, ticker, stock_data['name'],
            gemini_key=gemini_key or None,
            openai_key=openai_key or None,
            groq_key=groq_key or None,
        )
        print(f'[3/3] Analysis complete!')

        # Build response
        response_data = {
            'stock': {
                'ticker': stock_data['ticker'],
                'name': stock_data['name'],
                'market': stock_data['market'],
                'date': analysis_date,
                'price': stock_data['price'],
                'change': stock_data['change'],
                'marketCap': stock_data['marketCap'],
                'sector': stock_data['sector'],
            },
            'competitors': analysis.get('competitors', {}),
            'audit': analysis.get('audit', {}),
            'scores': analysis.get('scores', {}),
            'verdict': analysis.get('verdict', {}),
        }

        return jsonify(response_data)

    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': f'分析中にエラーが発生しました: {str(e)}'}), 500


@app.route('/api/export-pdf', methods=['POST'])
def api_export_pdf():
    """
    Generate print-friendly HTML for PDF export.
    Accepts: Full analysis data as JSON.
    Returns: HTML page with print stylesheet.
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'データがありません'}), 400

        stock = data.get('stock', {})
        analysis = {
            'competitors': data.get('competitors', {}),
            'audit': data.get('audit', {}),
            'scores': data.get('scores', {}),
            'verdict': data.get('verdict', {}),
        }

        html = generate_print_html(stock, analysis)
        return Response(html, mimetype='text/html')

    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': f'PDF生成エラー: {str(e)}'}), 500


@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint."""
    has_gemini = bool(os.environ.get('GEMINI_API_KEY', ''))
    has_openai = bool(os.environ.get('OPENAI_API_KEY', ''))
    has_groq = bool(os.environ.get('GROQ_API_KEY', ''))
    return jsonify({
        'status': 'ok',
        'hasGeminiKey': has_gemini,
        'hasOpenaiKey': has_openai,
        'hasGroqKey': has_groq,
        'version': '2.2',
    })


# ============================================================
# Main
# ============================================================

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5173))
    print(f'✨ Millennium Stock Analyzer v2.2 starting on port {port}')
    print(f'   GEMINI_API_KEY:  {"✅" if os.environ.get("GEMINI_API_KEY") else "❌"}')
    print(f'   GROQ_API_KEY:    {"✅" if os.environ.get("GROQ_API_KEY") else "❌ (⭐推奨・無料)"}')
    print(f'   OPENAI_API_KEY:  {"✅" if os.environ.get("OPENAI_API_KEY") else "❌"}')
    print(f'   Open: http://localhost:{port}')
    app.run(host='0.0.0.0', port=port, debug=True)

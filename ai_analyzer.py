"""
AI Analyzer — Multi-provider AI engine for 4-Phase stock analysis.
Supports: Gemini, OpenAI, Groq (free), and any OpenAI-compatible API.
"""
import os
import json
import re
import time


# ============================================================
# Configuration
# ============================================================

GEMINI_MODELS = ['gemini-2.0-flash', 'gemini-1.5-flash', 'gemini-2.0-flash-lite']
OPENAI_MODELS = ['gpt-4o-mini', 'gpt-3.5-turbo']
GROQ_MODELS = ['llama-3.3-70b-versatile', 'llama-3.1-8b-instant', 'gemma2-9b-it']
MAX_RETRIES = 2
BASE_DELAY = 15  # seconds


def analyze_stock(stock_context: str, ticker: str, stock_name: str,
                  gemini_key: str = None, openai_key: str = None,
                  groq_key: str = None) -> dict:
    """
    Run full 4-Phase analysis.
    Priority: Gemini → Groq (free) → OpenAI
    """
    prompt = _build_prompt(stock_context, ticker, stock_name)
    errors = []

    # Resolve keys
    g_key = gemini_key or os.environ.get('GEMINI_API_KEY', '')
    o_key = openai_key or os.environ.get('OPENAI_API_KEY', '')
    q_key = groq_key or os.environ.get('GROQ_API_KEY', '')

    # --- Try Gemini ---
    if g_key:
        result = _try_gemini(prompt, g_key, errors)
        if result is not None:
            return _validate_and_normalize(result, ticker, stock_name)

    # --- Try Groq (free tier is generous) ---
    if q_key:
        result = _try_openai_compatible(
            prompt, q_key, GROQ_MODELS,
            'https://api.groq.com/openai/v1', 'Groq', errors
        )
        if result is not None:
            return _validate_and_normalize(result, ticker, stock_name)

    # --- Try OpenAI ---
    if o_key:
        result = _try_openai_compatible(
            prompt, o_key, OPENAI_MODELS,
            None, 'OpenAI', errors  # None = default OpenAI URL
        )
        if result is not None:
            return _validate_and_normalize(result, ticker, stock_name)

    # --- All failed ---
    if not g_key and not o_key and not q_key:
        raise Exception(
            'APIキーが設定されていません。\n\n'
            '🔑 以下のいずれかのAPIキーを設定してください:\n'
            '① Groq（推奨・無料枠大）: https://console.groq.com/keys\n'
            '② Gemini: https://aistudio.google.com/apikey\n'
            '③ OpenAI: https://platform.openai.com/api-keys'
        )

    # Build helpful error message
    error_summary = '\n'.join(f'  • {e}' for e in errors[-4:])
    is_quota = any('quota' in e.lower() or '429' in e or 'limit' in e.lower() for e in errors)

    if is_quota:
        raise Exception(
            '⏳ APIのレート制限に達しています。\n\n'
            '対処法:\n'
            '① Groq APIキー（無料・高速）を設定: https://console.groq.com/keys\n'
            '② 1-2分待ってから再試行\n'
            '③ 日次上限の場合は翌日にリセットされます\n\n'
            f'詳細:\n{error_summary}'
        )

    raise Exception(f'分析に失敗しました。\n{error_summary}')


def _try_gemini(prompt: str, api_key: str, errors: list) -> dict | None:
    """Try Gemini models with retry logic."""
    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
    except Exception as e:
        errors.append(f'Gemini設定エラー: {e}')
        return None

    for model_name in GEMINI_MODELS:
        print(f'  → Gemini/{model_name} を試行中...')
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                model = genai.GenerativeModel(
                    model_name=model_name,
                    generation_config=genai.types.GenerationConfig(
                        temperature=0.7,
                        max_output_tokens=8192,
                        response_mime_type='application/json',
                    ),
                )
                response = model.generate_content(prompt)
                result = _parse_json_response(response.text)
                print(f'  ✅ 成功: Gemini/{model_name}')
                return result

            except Exception as e:
                err = str(e)
                is_quota = '429' in err or 'quota' in err.lower() or 'limit: 0' in err

                if is_quota and 'limit: 0' in err:
                    errors.append(f'Gemini日次クォータ枯渇')
                    print(f'  ❌ 日次クォータ枯渇。Geminiをスキップします。')
                    return None

                if is_quota and attempt < MAX_RETRIES:
                    delay_match = re.search(r'retry in (\d+\.?\d*)', err, re.IGNORECASE)
                    delay = float(delay_match.group(1)) if delay_match else BASE_DELAY
                    delay = min(delay, 90)
                    print(f'  ⏳ レート制限。{delay:.0f}秒後にリトライ...')
                    time.sleep(delay)
                else:
                    errors.append(f'Gemini/{model_name}: {err[:120]}')
                    print(f'  ⚠️ {model_name} 失敗')
                    break

    return None


def _try_openai_compatible(prompt: str, api_key: str, models: list,
                           base_url: str | None, provider_name: str,
                           errors: list) -> dict | None:
    """Try OpenAI-compatible API (OpenAI, Groq, etc.) with retry logic."""
    try:
        from openai import OpenAI
        kwargs = {'api_key': api_key}
        if base_url:
            kwargs['base_url'] = base_url
        client = OpenAI(**kwargs)
    except Exception as e:
        errors.append(f'{provider_name}設定エラー: {e}')
        return None

    for model_name in models:
        print(f'  → {provider_name}/{model_name} を試行中...')
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                response = client.chat.completions.create(
                    model=model_name,
                    messages=[
                        {'role': 'system', 'content': 'あなたは機関投資家レベルの株式アナリストです。必ず有効なJSON形式で回答してください。'},
                        {'role': 'user', 'content': prompt},
                    ],
                    temperature=0.7,
                    max_tokens=8192,
                    response_format={'type': 'json_object'},
                )
                raw = response.choices[0].message.content
                result = _parse_json_response(raw)
                print(f'  ✅ 成功: {provider_name}/{model_name}')
                return result

            except Exception as e:
                err = str(e)
                is_rate = '429' in err or 'rate' in err.lower() or 'quota' in err.lower()
                if is_rate and attempt < MAX_RETRIES:
                    print(f'  ⏳ {provider_name}レート制限。{BASE_DELAY}秒後にリトライ...')
                    time.sleep(BASE_DELAY)
                else:
                    errors.append(f'{provider_name}/{model_name}: {err[:120]}')
                    print(f'  ⚠️ {model_name} 失敗: {err[:80]}')
                    break

    return None


# ============================================================
# Helpers
# ============================================================

def _parse_json_response(raw_text: str) -> dict:
    """Parse JSON from various response formats."""
    try:
        return json.loads(raw_text)
    except json.JSONDecodeError:
        pass

    json_match = re.search(r'```json\s*(.*?)\s*```', raw_text, re.DOTALL)
    if json_match:
        return json.loads(json_match.group(1))

    json_match = re.search(r'\{.*\}', raw_text, re.DOTALL)
    if json_match:
        return json.loads(json_match.group(0))

    raise ValueError(f'JSONパースに失敗: {raw_text[:300]}')


def _build_prompt(stock_context: str, ticker: str, stock_name: str) -> str:
    """Build the analysis prompt."""
    return f"""あなたは20年以上の経験を持つ機関投資家レベルの株式アナリストです。
以下の銘柄データを基に、4Phase の徹底分析を行い、結果を **厳密にJSON形式** で返してください。

{stock_context}

## 分析対象
- 銘柄コード: {ticker}
- 銘柄名: {stock_name}

## あなたのタスク
以下の4Phaseの分析を行い、JSONで結果を返してください。
データが不明な項目は推定値として「⚠️推定」と注記してください。

## 出力JSON形式（この構造に厳密に従うこと）

{{
  "competitors": {{
    "rivals": [
      {{"name": "ライバルA名 (コード)", "reason": "選定理由"}},
      {{"name": "ライバルB名 (コード)", "reason": "選定理由"}},
      {{"name": "ライバルC名 (コード)", "reason": "選定理由"}}
    ],
    "rows": [
      {{
        "label": "成長力 (CAGR)",
        "metric": "売上/EPS成長率",
        "target": "対象銘柄のデータ",
        "rivalA": "ライバルAのデータ",
        "rivalB": "ライバルBのデータ",
        "rivalC": "ライバルCのデータ",
        "winner": "🏆 勝者名 — 理由"
      }},
      {{"label": "収益性 (Margin)", "metric": "営業利益率/ROE", "target": "...", "rivalA": "...", "rivalB": "...", "rivalC": "...", "winner": "..."}},
      {{"label": "バリュエーション", "metric": "PER/PBR/EV/EBITDA", "target": "...", "rivalA": "...", "rivalB": "...", "rivalC": "...", "winner": "..."}},
      {{"label": "財務健全性", "metric": "自己資本比率/FCF", "target": "...", "rivalA": "...", "rivalB": "...", "rivalC": "...", "winner": "..."}},
      {{"label": "資本効率", "metric": "ROIC/従業員1人当たり営業利益", "target": "...", "rivalA": "...", "rivalB": "...", "rivalC": "...", "winner": "..."}},
      {{"label": "競争優位性 (Moat)", "metric": "特許/ブランド/NW効果", "target": "...", "rivalA": "...", "rivalB": "...", "rivalC": "...", "winner": "..."}},
      {{"label": "株価パフォーマンス", "metric": "1年/3年/5年リターン", "target": "...", "rivalA": "...", "rivalB": "...", "rivalC": "...", "winner": "..."}}
    ],
    "conclusion": "相対的結論のテキスト"
  }},
  "audit": {{
    "financial": {{
      "bspl": {{"label": "BS/PLの異常値検出", "value": "分析テキスト", "tag": "good|warn|bad", "tagText": "タグテキスト"}},
      "shareholder": {{"label": "株主還元の持続性", "value": "分析テキスト", "tag": "good|warn|bad", "tagText": "タグテキスト"}}
    }},
    "macro": {{
      "recession": {{"label": "不況耐性", "value": "分析テキスト", "tag": "good|warn|bad", "tagText": "タグテキスト"}},
      "inflation": {{"label": "プライシングパワー", "value": "分析テキスト", "tag": "good|warn|bad", "tagText": "タグテキスト"}},
      "interest": {{"label": "金利感応度", "value": "分析テキスト", "tag": "good|warn|bad", "tagText": "タグテキスト"}}
    }},
    "technical": {{
      "trend": {{"label": "トレンド判定", "value": "分析テキスト", "tag": "good|warn|bad", "tagText": "タグテキスト"}},
      "momentum": {{"label": "モメンタム", "value": "分析テキスト", "tag": "good|warn|bad", "tagText": "タグテキスト"}},
      "supply": {{"label": "需給状況", "value": "分析テキスト", "tag": "good|warn|bad", "tagText": "タグテキスト"}}
    }},
    "risk": {{
      "drawdown": {{"label": "最大ドローダウン", "value": "分析テキスト", "tag": "good|warn|bad", "tagText": "タグテキスト"}},
      "concentration": {{"label": "事業集中リスク", "value": "分析テキスト", "tag": "good|warn|bad", "tagText": "タグテキスト"}},
      "regulation": {{"label": "規制リスク", "value": "分析テキスト", "tag": "good|warn|bad", "tagText": "タグテキスト"}}
    }}
  }},
  "scores": {{
    "items": [
      {{"name": "超成長性", "score": 0, "reason": "根拠"}},
      {{"name": "収益性", "score": 0, "reason": "根拠"}},
      {{"name": "財務健全性", "score": 0, "reason": "根拠"}},
      {{"name": "割安度", "score": 0, "reason": "根拠"}},
      {{"name": "経済的堀", "score": 0, "reason": "根拠"}},
      {{"name": "経営陣の質", "score": 0, "reason": "根拠"}},
      {{"name": "テクニカル", "score": 0, "reason": "根拠"}},
      {{"name": "機関投資家", "score": 0, "reason": "根拠"}},
      {{"name": "カタリスト", "score": 0, "reason": "根拠"}},
      {{"name": "競合優位性", "score": 0, "reason": "根拠"}}
    ],
    "confidence": 0
  }},
  "verdict": {{
    "action": "💪 Strong Buy | 👍 Buy | 🤔 Hold/Watch | ❌ Avoid",
    "summary": "総合判定の要約テキスト",
    "portfolioRatio": "推奨比率",
    "scenarios": {{
      "main": {{"price": "¥X,XXX", "basis": "算出根拠", "label": "メインシナリオ"}},
      "bull": {{"price": "¥X,XXX", "basis": "上振れ要因", "label": "ブルシナリオ"}},
      "bear": {{"price": "¥X,XXX", "basis": "下振れ要因", "label": "ベアシナリオ"}}
    }},
    "risks": ["リスク1", "リスク2", "リスク3"],
    "monitors": ["モニタリング指標1", "モニタリング指標2", "モニタリング指標3"]
  }}
}}

## 重要なルール
- スコアは0〜100の整数で、忖度なしに客観的に採点
- tag は "good", "warn", "bad" のいずれかのみ
- confidence は 0〜100 のデータ充足度
- 確信度の低い情報には「⚠️推定」と必ず注記
- JSON以外のテキストは絶対に出力しないこと"""


def _validate_and_normalize(data: dict, ticker: str, stock_name: str) -> dict:
    """Validate and normalize AI response data."""
    if 'competitors' not in data:
        data['competitors'] = _default_competitors()
    if 'audit' not in data:
        data['audit'] = _default_audit()
    if 'scores' not in data:
        data['scores'] = _default_scores()
    if 'verdict' not in data:
        data['verdict'] = _default_verdict()

    if 'items' in data.get('scores', {}):
        for item in data['scores']['items']:
            if not isinstance(item.get('score'), (int, float)):
                item['score'] = 50
            item['score'] = max(0, min(100, int(item['score'])))

    conf = data.get('scores', {}).get('confidence', 50)
    if not isinstance(conf, (int, float)):
        conf = 50
    data['scores']['confidence'] = max(0, min(100, int(conf)))

    valid_tags = {'good', 'warn', 'bad'}
    for section in data.get('audit', {}).values():
        if isinstance(section, dict):
            for item in section.values():
                if isinstance(item, dict) and item.get('tag') not in valid_tags:
                    item['tag'] = 'warn'

    return data


def _default_competitors():
    return {
        'rivals': [
            {'name': 'N/A', 'reason': 'データ取得失敗'},
            {'name': 'N/A', 'reason': 'データ取得失敗'},
            {'name': 'N/A', 'reason': 'データ取得失敗'},
        ],
        'rows': [],
        'conclusion': '分析データを取得できませんでした。',
    }

def _default_audit():
    return {
        'financial': {
            'bspl': {'label': 'BS/PLの異常値検出', 'value': 'N/A', 'tag': 'warn', 'tagText': '不明'},
            'shareholder': {'label': '株主還元の持続性', 'value': 'N/A', 'tag': 'warn', 'tagText': '不明'},
        },
        'macro': {
            'recession': {'label': '不況耐性', 'value': 'N/A', 'tag': 'warn', 'tagText': '不明'},
            'inflation': {'label': 'プライシングパワー', 'value': 'N/A', 'tag': 'warn', 'tagText': '不明'},
            'interest': {'label': '金利感応度', 'value': 'N/A', 'tag': 'warn', 'tagText': '不明'},
        },
        'technical': {
            'trend': {'label': 'トレンド判定', 'value': 'N/A', 'tag': 'warn', 'tagText': '不明'},
            'momentum': {'label': 'モメンタム', 'value': 'N/A', 'tag': 'warn', 'tagText': '不明'},
            'supply': {'label': '需給状況', 'value': 'N/A', 'tag': 'warn', 'tagText': '不明'},
        },
        'risk': {
            'drawdown': {'label': '最大ドローダウン', 'value': 'N/A', 'tag': 'warn', 'tagText': '不明'},
            'concentration': {'label': '事業集中リスク', 'value': 'N/A', 'tag': 'warn', 'tagText': '不明'},
            'regulation': {'label': '規制リスク', 'value': 'N/A', 'tag': 'warn', 'tagText': '不明'},
        },
    }

def _default_scores():
    return {
        'items': [
            {'name': '超成長性', 'score': 50, 'reason': 'N/A'},
            {'name': '収益性', 'score': 50, 'reason': 'N/A'},
            {'name': '財務健全性', 'score': 50, 'reason': 'N/A'},
            {'name': '割安度', 'score': 50, 'reason': 'N/A'},
            {'name': '経済的堀', 'score': 50, 'reason': 'N/A'},
            {'name': '経営陣の質', 'score': 50, 'reason': 'N/A'},
            {'name': 'テクニカル', 'score': 50, 'reason': 'N/A'},
            {'name': '機関投資家', 'score': 50, 'reason': 'N/A'},
            {'name': 'カタリスト', 'score': 50, 'reason': 'N/A'},
            {'name': '競合優位性', 'score': 50, 'reason': 'N/A'},
        ],
        'confidence': 30,
    }

def _default_verdict():
    return {
        'action': '🤔 Hold/Watch',
        'summary': '十分なデータがありません。',
        'portfolioRatio': '0%',
        'scenarios': {
            'main': {'price': 'N/A', 'basis': 'データ不足', 'label': 'メインシナリオ'},
            'bull': {'price': 'N/A', 'basis': 'データ不足', 'label': 'ブルシナリオ'},
            'bear': {'price': 'N/A', 'basis': 'データ不足', 'label': 'ベアシナリオ'},
        },
        'risks': ['データ不足による分析精度の低下'],
        'monitors': ['定期的なデータ更新を推奨'],
    }

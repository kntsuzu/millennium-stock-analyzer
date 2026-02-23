"""
Stock data fetcher — Scrapes Yahoo Finance Japan and Kabutan for real-time stock info.
"""
import requests
from bs4 import BeautifulSoup
import re
import json


HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept-Language': 'ja,en-US;q=0.9,en;q=0.8',
}


def fetch_stock_data(ticker: str) -> dict:
    """
    Fetch stock data from multiple sources.
    Returns a dict with stock info or raises an exception.
    """
    # Determine if JP or US stock
    is_jp = ticker.isdigit() and len(ticker) == 4

    if is_jp:
        return _fetch_jp_stock(ticker)
    else:
        return _fetch_us_stock(ticker)


def _fetch_jp_stock(ticker: str) -> dict:
    """Fetch Japanese stock data from Yahoo Finance Japan + Kabutan."""
    data = {
        'ticker': ticker,
        'name': '',
        'market': '',
        'price': 0,
        'change': 0,
        'marketCap': '',
        'sector': '',
        'per': '',
        'pbr': '',
        'dividendYield': '',
        'roe': '',
        'operatingMargin': '',
        'equityRatio': '',
        'eps': '',
        'raw_info': '',
    }

    # --- Yahoo Finance Japan ---
    try:
        yahoo_url = f'https://finance.yahoo.co.jp/quote/{ticker}.T'
        resp = requests.get(yahoo_url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, 'html.parser')

        # Company name
        title_el = soup.find('h1')
        if title_el:
            name_text = title_el.get_text(strip=True)
            # Extract name (format: "銘柄名(コード)")
            match = re.match(r'(.+?)\s*[\(（]', name_text)
            data['name'] = match.group(1) if match else name_text

        # Price
        price_el = soup.select_one('span._3BGK5SVf, span.stoksPrice')
        if price_el:
            price_text = price_el.get_text(strip=True).replace(',', '')
            try:
                data['price'] = float(price_text)
            except ValueError:
                pass

        # Change percentage
        change_el = soup.select_one('span._3rXWJKZF, span.change')
        if change_el:
            change_text = change_el.get_text(strip=True)
            pct_match = re.search(r'[（(]([+\-−]?[\d.]+)%[）)]', change_text)
            if pct_match:
                try:
                    data['change'] = float(pct_match.group(1).replace('−', '-'))
                except ValueError:
                    pass

    except Exception as e:
        print(f'[Yahoo Finance] Error fetching {ticker}: {e}')

    # --- Kabutan for fundamental data ---
    try:
        kabutan_url = f'https://kabutan.jp/stock/?code={ticker}'
        resp = requests.get(kabutan_url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, 'html.parser')

        # Company name fallback
        title_el = soup.select_one('div.company_block h3')
        if title_el and not data['name']:
            data['name'] = title_el.get_text(strip=True)

        # Market
        market_el = soup.select_one('span.market')
        if market_el:
            data['market'] = market_el.get_text(strip=True)

        # Sector
        category_el = soup.select_one('div.company_block p')
        if category_el:
            text = category_el.get_text(strip=True)
            data['sector'] = text

        # Financial data from Kabutan table
        tables = soup.select('table')
        raw_table_text = []
        for table in tables:
            rows = table.select('tr')
            for row in rows:
                cells = row.select('th, td')
                row_text = ' | '.join(c.get_text(strip=True) for c in cells)
                raw_table_text.append(row_text)

                # Extract specific fields
                if len(cells) >= 2:
                    label = cells[0].get_text(strip=True)
                    value = cells[1].get_text(strip=True)

                    if 'PER' in label and '倍' in value:
                        data['per'] = value
                    elif 'PBR' in label and '倍' in value:
                        data['pbr'] = value
                    elif '配当利回' in label:
                        data['dividendYield'] = value
                    elif 'ROE' in label:
                        data['roe'] = value
                    elif '時価総額' in label:
                        data['marketCap'] = value
                    elif 'EPS' in label:
                        data['eps'] = value

        data['raw_info'] = '\n'.join(raw_table_text[:50])

    except Exception as e:
        print(f'[Kabutan] Error fetching {ticker}: {e}')

    # --- Kabutan finance page for more data ---
    try:
        fin_url = f'https://kabutan.jp/stock/finance?code={ticker}'
        resp = requests.get(fin_url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, 'html.parser')

        tables = soup.select('table')
        for table in tables:
            rows = table.select('tr')
            for row in rows:
                cells = row.select('th, td')
                if len(cells) >= 2:
                    label = cells[0].get_text(strip=True)
                    value = cells[1].get_text(strip=True)
                    if '営業利益率' in label:
                        data['operatingMargin'] = value
                    elif '自己資本比率' in label:
                        data['equityRatio'] = value

        # Collect full financial page text for AI context
        fin_text = soup.get_text(separator='\n', strip=True)
        # Keep first 3000 chars for AI context
        data['raw_info'] += '\n\n--- Financial Page ---\n' + fin_text[:3000]

    except Exception as e:
        print(f'[Kabutan Finance] Error: {e}')

    # Fallback name
    if not data['name']:
        data['name'] = f'銘柄 {ticker}'

    return data


def _fetch_us_stock(ticker: str) -> dict:
    """Fetch US stock data (basic fallback)."""
    data = {
        'ticker': ticker.upper(),
        'name': ticker.upper(),
        'market': 'US Market',
        'price': 0,
        'change': 0,
        'marketCap': 'N/A',
        'sector': 'N/A',
        'per': 'N/A',
        'pbr': 'N/A',
        'dividendYield': 'N/A',
        'roe': 'N/A',
        'operatingMargin': 'N/A',
        'equityRatio': 'N/A',
        'eps': 'N/A',
        'raw_info': f'US stock: {ticker.upper()}. Please analyze based on your knowledge.',
    }

    # Try Yahoo Finance US
    try:
        url = f'https://finance.yahoo.com/quote/{ticker.upper()}/'
        resp = requests.get(url, headers=HEADERS, timeout=10)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.text, 'html.parser')
            title = soup.find('h1')
            if title:
                data['name'] = title.get_text(strip=True)
    except Exception:
        pass

    return data


def format_stock_context(data: dict) -> str:
    """
    Format stock data into a context string for the AI prompt.
    """
    lines = [
        f"=== 銘柄情報 ===",
        f"銘柄コード: {data['ticker']}",
        f"銘柄名: {data['name']}",
        f"市場: {data['market']}",
        f"現在株価: {data['price']}",
        f"前日比: {data['change']}%",
        f"時価総額: {data['marketCap']}",
        f"セクター: {data['sector']}",
        f"PER: {data['per']}",
        f"PBR: {data['pbr']}",
        f"配当利回り: {data['dividendYield']}",
        f"ROE: {data['roe']}",
        f"営業利益率: {data['operatingMargin']}",
        f"自己資本比率: {data['equityRatio']}",
        f"EPS: {data['eps']}",
        "",
        "=== 詳細データ ===",
        data.get('raw_info', ''),
    ]
    return '\n'.join(lines)

import datetime
import random
import requests
import pandas as pd
from django.core.cache import cache

def get_data(symbol):
    data = cache.get(symbol)  # try to get data from memory
    if not data:
        data = call_api(symbol)
        cache.set(symbol, data, 3600) # cache 60 min.
        return data


def generate_mock_crypto_data(cypto_currency, market, days=60, base_price=65000.0):
    """Generate reasonable mock BTC/USD daily data for fallback use."""
    today = datetime.date.today()
    data = {}
    price = base_price
    random.seed(42)
    for i in range(days):
        date = today - datetime.timedelta(days=i)
        change_percent = random.uniform(-0.05, 0.05)
        open_price = price
        close_price = max(1000.0, open_price * (1 + change_percent))
        high_price = max(open_price, close_price) * random.uniform(1.0005, 1.018)
        low_price = min(open_price, close_price) * random.uniform(0.982, 0.9995)
        data[date.isoformat()] = {
            '1a. open (USD)': f'{open_price:.2f}',
            '1b. high (USD)': f'{high_price:.2f}',
            '2a. low (USD)': f'{low_price:.2f}',
            '2b. close (USD)': f'{close_price:.2f}',
            '5. volume': f'{random.uniform(1000, 5000):.2f}',
            '6. market cap (USD)': f'{random.uniform(1e12, 2e12):.2f}',
        }
        price = close_price * random.uniform(0.98, 1.02)
    return data

def get_crypto_data(cypto_currency, market, API_KEY=None):
    if not API_KEY:
        return generate_mock_crypto_data(cypto_currency, market, base_price=73000.0)

    url = f'https://www.alphavantage.co/query?function=DIGITAL_CURRENCY_DAILY&symbol={cypto_currency}&market={market}&apikey={API_KEY}'
    try:
        r = requests.get(url, timeout=10)
        dataIntraday = r.json()
    except Exception as exc:
        print(f"API request failed: {exc}. Using mock data instead.")
        return generate_mock_crypto_data(cypto_currency, market, base_price=73000.0)

    if 'Error Message' in dataIntraday or 'Note' in dataIntraday or 'Information' in dataIntraday:
        print("API returned an error or rate-limit response. Using mock data instead.")
        return generate_mock_crypto_data(cypto_currency, market, base_price=73000.0)

    time_series = dataIntraday.get('Time Series (Digital Currency Daily)')
    if not isinstance(time_series, dict):
        print("API response missing expected time series. Using mock data instead.")
        return generate_mock_crypto_data(cypto_currency, market, base_price=73000.0)

    return time_series

def convert_to_df_crypto(data):
    """Convert the result JSON in pandas dataframe"""
    df = pd.DataFrame.from_dict(data, orient='index')
    df = df.reset_index()

    # Rename columns for both mock and real Alphavantage data formats.
    rename_map = {"index": "date"}
    if "1a. open (USD)" in df.columns:
        rename_map.update({
            "1a. open (USD)": "open",
            "1b. high (USD)": "high",
            "2a. low (USD)": "low",
            "2b. close (USD)": "close",
        })
    elif "1. open" in df.columns:
        rename_map.update({
            "1. open": "open",
            "2. high": "high",
            "3. low": "low",
            "4. close": "close",
        })

    df = df.rename(index=str, columns=rename_map)

    # Change to datetime
    df['date'] = pd.to_datetime(df['date'])

    # Sort data according to date
    df = df.sort_values(by=['date'])

    # Change the datatype for core price columns
    for col in ['open', 'close', 'high', 'low']:
        if col in df.columns:
            df[col] = df[col].astype(float)

    return df

if __name__ == '__main__':
    result = get_crypto_data('BTC', 'USD', None)
    print('Returned', len(result), 'days of data')
    print('Latest date:', next(iter(result)))
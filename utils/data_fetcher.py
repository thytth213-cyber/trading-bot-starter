"""
Data Fetcher Utility
====================
Downloads historical stock/crypto data using yfinance.
Caches data locally to avoid re-downloading.
"""

import os
import pandas as pd
import yfinance as yf
from datetime import datetime, timedelta


DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


def fetch_data(
    ticker: str,
    start: str = None,
    end: str = None,
    period: str = "2y",
    interval: str = "1d",
    use_cache: bool = True,
) -> pd.DataFrame:
    """
    Fetch historical OHLCV data for a given ticker.

    Args:
        ticker: Stock/crypto symbol (e.g., 'AAPL', 'BTC-USD', 'ETH-USD')
        start: Start date string 'YYYY-MM-DD' (optional, overrides period)
        end: End date string 'YYYY-MM-DD' (optional, defaults to today)
        period: Time period to download (e.g., '1y', '2y', '5y', 'max')
        interval: Data interval ('1d', '1h', '5m', etc.)
        use_cache: Whether to use cached data if available

    Returns:
        DataFrame with columns: Open, High, Low, Close, Volume
    """
    os.makedirs(DATA_DIR, exist_ok=True)

    # Build cache filename
    cache_name = f"{ticker}_{interval}_{period}.csv"
    if start:
        cache_name = f"{ticker}_{interval}_{start}_{end or 'now'}.csv"
    cache_path = os.path.join(DATA_DIR, cache_name)

    # Return cached data if available and fresh (less than 1 day old)
    if use_cache and os.path.exists(cache_path):
        file_age = datetime.now() - datetime.fromtimestamp(os.path.getmtime(cache_path))
        if file_age < timedelta(days=1):
            print(f"  Using cached data: {cache_path}")
            df = pd.read_csv(cache_path, index_col=0, parse_dates=True)
            # Ensure index is proper DatetimeIndex for Backtrader compatibility
            df.index = pd.to_datetime(df.index, utc=True)
            df.index = df.index.tz_localize(None)
            return df

    # Download from Yahoo Finance
    print(f"  Downloading {ticker} data from Yahoo Finance...")
    stock = yf.Ticker(ticker)

    if start:
        df = stock.history(start=start, end=end, interval=interval)
    else:
        df = stock.history(period=period, interval=interval)

    if df.empty:
        raise ValueError(f"No data returned for {ticker}. Check the ticker symbol.")

    # Keep only OHLCV columns
    columns_to_keep = ["Open", "High", "Low", "Close", "Volume"]
    df = df[[col for col in columns_to_keep if col in df.columns]]

    # Remove timezone info for Backtrader compatibility
    if df.index.tz is not None:
        df.index = df.index.tz_localize(None)

    # Cache the data
    df.to_csv(cache_path)
    print(f"  Cached data to: {cache_path}")

    return df


def fetch_multiple(tickers: list, **kwargs) -> dict:
    """
    Fetch data for multiple tickers.

    Returns:
        Dictionary mapping ticker -> DataFrame
    """
    data = {}
    for ticker in tickers:
        print(f"\nFetching {ticker}...")
        try:
            data[ticker] = fetch_data(ticker, **kwargs)
            print(f"  Got {len(data[ticker])} rows")
        except Exception as e:
            print(f"  ERROR fetching {ticker}: {e}")
    return data


# ---- Quick test ----
if __name__ == "__main__":
    # Test with Apple stock
    df = fetch_data("AAPL", period="1y")
    print(f"\nAPPL data shape: {df.shape}")
    print(df.tail())

    # Test with Bitcoin
    df = fetch_data("BTC-USD", period="1y")
    print(f"\nBTC-USD data shape: {df.shape}")
    print(df.tail())

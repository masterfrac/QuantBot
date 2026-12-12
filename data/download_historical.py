
import pandas as pd

from datetime import datetime, timedelta, timezone
from exchange.market_data_client import MarketDataClient


def download_data():

    client = MarketDataClient()

    print("Connecting to Binance Public API...")

    if not client.connect():
        return

    symbol = "BTC/USDT"
    timeframe = "15m"
    total_candles = 10000

    # Start 120 days ago
    start_time = datetime.now(timezone.utc) - timedelta(days=120)

    since = int(start_time.timestamp() * 1000)

    print(f"\nDownloading {total_candles} candles...")
    print(f"Symbol: {symbol}")
    print(f"Timeframe: {timeframe}")

    candles = client.get_historical_data_paginated(
        symbol=symbol,
        timeframe=timeframe,
        total_candles=total_candles,
        since=since
    )

    if not candles:
        print("No historical data received.")
        return

    columns = [
        "timestamp",
        "open",
        "high",
        "low",
        "close",
        "volume"
    ]

    df = pd.DataFrame(candles, columns=columns)

    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        unit="ms",
        utc=True
    )

    filename = "data/BTC_USDT_15m.csv"

    df.to_csv(filename, index=False)

    print("\nDOWNLOAD COMPLETED")
    print("---------------------------")
    print(f"Total candles: {len(df)}")
    print(f"First candle: {df['timestamp'].iloc[0]}")
    print(f"Last candle: {df['timestamp'].iloc[-1]}")
    print(f"Saved to: {filename}")


if __name__ == "__main__":
    download_data()

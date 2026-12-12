
import pandas as pd

from exchange.binance_client import BinanceClient


def collect_market_data():

    client = BinanceClient()

    if not client.connect():
        return

    symbols = [
        "BTC/USDT",
        "ETH/USDT",
        "SOL/USDT",
        "XRP/USDT"
    ]

    columns = [
        "timestamp",
        "open",
        "high",
        "low",
        "close",
        "volume"
    ]

    for symbol in symbols:

        print(f"\nDownloading {symbol} data...")

        candles = client.get_historical_data(
            symbol=symbol,
            timeframe="15m",
            limit=1000
        )

        if not candles:
            continue

        df = pd.DataFrame(
            candles,
            columns=columns
        )

        df["timestamp"] = pd.to_datetime(
            df["timestamp"],
            unit="ms",
            utc=True
        )

        filename = symbol.replace("/", "_")

        df.to_csv(
            f"data/{filename}_15m.csv",
            index=False
        )

        print(f"Saved {len(df)} candles for {symbol}")


if __name__ == "__main__":
    collect_market_data()

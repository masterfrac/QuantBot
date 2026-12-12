
import ccxt


class MarketDataClient:

    def __init__(self):
        self.exchange = ccxt.binance({
            "enableRateLimit": True,
            "timeout": 15000,
            "options": {
                "defaultType": "spot"
            }
        })

    def connect(self):
        try:
            markets = self.exchange.load_markets()

            print("Binance Public API Connected!")
            print(f"Available markets: {len(markets)}")

            return True

        except Exception as error:
            print(f"Connection Error: {error}")
            return False

    def get_historical_data(
        self,
        symbol,
        timeframe="15m",
        limit=1000,
        since=None
    ):
        try:
            candles = self.exchange.fetch_ohlcv(
                symbol,
                timeframe=timeframe,
                since=since,
                limit=limit
            )

            return candles

        except Exception as error:
            print(f"Historical Data Error: {error}")
            return None

    def get_historical_data_paginated(
        self,
        symbol,
        timeframe="15m",
        total_candles=10000,
        since=None
    ):

        if total_candles <= 0:
            raise ValueError("total_candles must be positive")

        if since is None:
            raise ValueError(
                "Provide a starting timestamp in milliseconds"
            )

        timeframe_ms = (
            self.exchange.parse_timeframe(timeframe) * 1000
        )

        all_candles = []
        current_since = since

        try:
            while len(all_candles) < total_candles:

                remaining = total_candles - len(all_candles)
                request_limit = min(1000, remaining)

                candles = self.exchange.fetch_ohlcv(
                    symbol,
                    timeframe=timeframe,
                    since=current_since,
                    limit=request_limit
                )

                if not candles:
                    break

                new_candles = [
                    candle for candle in candles
                    if candle[0] >= current_since
                ]

                if not new_candles:
                    break

                all_candles.extend(new_candles)

                next_since = new_candles[-1][0] + timeframe_ms

                if next_since <= current_since:
                    break

                current_since = next_since

                if len(candles) < request_limit:
                    break

            # Remove duplicate timestamps and sort.
            unique_candles = {
                candle[0]: candle
                for candle in all_candles
            }

            result = sorted(unique_candles.values())

            return result[:total_candles]

        except Exception as error:
            print(f"Pagination Error: {error}")
            return None

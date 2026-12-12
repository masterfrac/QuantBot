

import ccxt


class BinanceClient:

    def __init__(self):

        self.exchange = ccxt.binance({
            "enableRateLimit": True,
            "timeout": 15000,
            "options": {
                "defaultType": "spot"
            }
        })

        self.exchange.set_sandbox_mode(True)

    def connect(self):

        try:
            markets = self.exchange.load_markets()

            print("Binance Testnet Connected!")
            print(f"Available markets: {len(markets)}")

            return True

        except Exception as error:
            print(f"Connection Error: {error}")
            return False

    def get_price(self, symbol):

        try:
            ticker = self.exchange.fetch_ticker(symbol)
            return ticker["last"]

        except Exception as error:
            print(f"Price Error: {error}")
            return None

    def get_historical_data(
        self,
        symbol,
        timeframe="15m",
        limit=1000
    ):

        try:
            candles = self.exchange.fetch_ohlcv(
                symbol,
                timeframe=timeframe,
                limit=limit
            )

            return candles

        except Exception as error:
            print(f"Historical Data Error: {error}")
            return None

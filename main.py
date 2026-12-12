
from exchange.binance_client import BinanceClient


def main():

    print("==============================")
    print("       QUANTBOT V1.0")
    print("==============================")

    binance = BinanceClient()

    print("\nConnecting to Binance...")

    if not binance.connect():
        print("Connection failed.")
        return

    symbols = [
        "BTC/USDT",
        "ETH/USDT",
        "SOL/USDT",
        "XRP/USDT"
    ]

    print("\nCRYPTOCURRENCY MARKET PRICES")
    print("------------------------------")

    for symbol in symbols:

        price = binance.get_price(symbol)

        if price is not None:
            print(f"{symbol}: {price} USDT")

    print("\nQuantBot execution completed.")


if __name__ == "__main__":
    main()

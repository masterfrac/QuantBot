
import pandas as pd
from indicators.technical_indicators import TechnicalIndicators


def test_indicator_calculations():

    df = pd.read_csv(
        "data/BTC_USDT_15m.csv"
    )

    engine = TechnicalIndicators(df)

    result = engine.calculate_all()

    expected_columns = [
        "EMA_9",
        "EMA_20",
        "EMA_50",
        "EMA_200",
        "RSI",
        "MACD",
        "MACD_SIGNAL",
        "MACD_HIST",
        "BB_UPPER",
        "BB_LOWER",
        "ATR",
        "VOLUME_SMA"
    ]

    for column in expected_columns:
        assert column in result.columns

    assert result["EMA_9"].notna().any()
    assert result["RSI"].notna().any()

    print("All indicator calculations passed!")

    print("\nLatest indicator values:")

    print(result.iloc[-1][expected_columns])


if __name__ == "__main__":
    test_indicator_calculations()

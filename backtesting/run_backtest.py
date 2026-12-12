
import pandas as pd

from indicators.technical_indicators import TechnicalIndicators
from strategies.ema_rsi_strategy import EMARsiStrategy
from backtesting.backtest_engine import BacktestEngine


def main():

    print("\nQUANTBOT BACKTEST ENGINE")
    print("=" * 45)

    # STEP 1: LOAD HISTORICAL DATA

    df = pd.read_csv("data/BTC_USDT_15m.csv")

    print(f"Loaded candles: {len(df)}")

    # STEP 2: CALCULATE TECHNICAL INDICATORS

    indicator_engine = TechnicalIndicators(df)

    df = indicator_engine.calculate_all()

    print("Technical indicators calculated.")

    # STEP 3: INITIALIZE STRATEGY

    strategy = EMARsiStrategy()

    print("Trading strategy initialized.")

    # STEP 4: INITIALIZE BACKTEST ENGINE

    backtester = BacktestEngine(
    strategy=strategy,
    initial_balance=1000,
    fee_rate=0.001,
    slippage=0.0005,
    risk_per_trade=0.01,
    assumed_stop_pct=0.02
)

    # STEP 5: RUN BACKTEST

    print("\nRunning historical simulation...")

    result = backtester.run(df)

    metrics = result["metrics"]

    # STEP 6: DISPLAY RESULTS

    print("\nBACKTEST RESULTS")
    print("=" * 45)

    for key, value in metrics.items():

        if isinstance(value, float):
            print(f"{key}: {value:.4f}")
        else:
            print(f"{key}: {value}")

    # STEP 7: SAVE TRADES

    result["trades"].to_csv(
        "data/backtest_trades.csv",
        index=False
    )

    # STEP 8: SAVE EQUITY CURVE

    result["equity_curve"].to_csv(
        "data/equity_curve.csv",
        index=False,
        header=["equity"]
    )

    print("\nBacktesting completed!")
    print("Trade history saved.")
    print("Equity curve saved.")


if __name__ == "__main__":
    main()

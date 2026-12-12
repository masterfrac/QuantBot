
import pandas as pd

from strategies.ema_rsi_strategy import EMARsiStrategy


# ==========================================
# TEST 1: BUY SIGNAL
# ==========================================

def test_buy_signal():

    df = pd.DataFrame([{
        "EMA_9": 110,
        "EMA_20": 105,
        "EMA_50": 100,
        "RSI": 60,
        "MACD": 5,
        "MACD_SIGNAL": 3,
        "volume": 150,
        "VOLUME_SMA": 100
    }])

    strategy = EMARsiStrategy()

    assert strategy.generate_signal(df) == "BUY"


# ==========================================
# TEST 2: HOLD SIGNAL
# ==========================================

def test_hold_signal():

    df = pd.DataFrame([{
        "EMA_9": 100,
        "EMA_20": 105,
        "EMA_50": 110,
        "RSI": 45,
        "MACD": -2,
        "MACD_SIGNAL": 0,
        "volume": 100,
        "VOLUME_SMA": 100
    }])

    strategy = EMARsiStrategy()

    assert strategy.generate_signal(df) == "HOLD"


# ==========================================
# TEST 3: SELL SIGNAL
# ==========================================

def test_sell_signal():

    df = pd.DataFrame([{
        "EMA_9": 90,
        "EMA_20": 100,
        "EMA_50": 110,
        "RSI": 40,
        "MACD": -3,
        "MACD_SIGNAL": -1,
        "volume": 150,
        "VOLUME_SMA": 100
    }])

    strategy = EMARsiStrategy()

    assert strategy.generate_signal(df) == "SELL"


# ==========================================
# TEST 4: EMPTY DATAFRAME
# ==========================================

def test_empty_dataframe():

    df = pd.DataFrame()

    strategy = EMARsiStrategy()

    assert strategy.generate_signal(df) == "HOLD"


# ==========================================
# TEST 5: MISSING INDICATOR VALUE
# ==========================================

def test_missing_indicator_value():

    df = pd.DataFrame([{
        "EMA_9": 110,
        "EMA_20": 105,
        "EMA_50": 100,
        "RSI": float("nan"),
        "MACD": 5,
        "MACD_SIGNAL": 3,
        "volume": 150,
        "VOLUME_SMA": 100
    }])

    strategy = EMARsiStrategy()

    assert strategy.generate_signal(df) == "HOLD"


# ==========================================
# TEST 6: EQUAL VOLUME
# ==========================================

def test_equal_volume_returns_hold():

    df = pd.DataFrame([{
        "EMA_9": 90,
        "EMA_20": 100,
        "EMA_50": 110,
        "RSI": 40,
        "MACD": -3,
        "MACD_SIGNAL": -1,
        "volume": 100,
        "VOLUME_SMA": 100
    }])

    strategy = EMARsiStrategy()

    assert strategy.generate_signal(df) == "HOLD"

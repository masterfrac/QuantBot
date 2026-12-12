
import pandas as pd


class TechnicalIndicators:

    def __init__(self, dataframe):
        self.df = dataframe.copy()

        required_columns = [
            "open", "high", "low", "close", "volume"
        ]

        missing = [
            col for col in required_columns
            if col not in self.df.columns
        ]

        if missing:
            raise ValueError(
                f"Missing columns: {missing}"
            )

        for col in required_columns:
            self.df[col] = pd.to_numeric(
                self.df[col], errors="raise"
            )

    # -------------------------
    # EXPONENTIAL MOVING AVERAGE
    # -------------------------

    def calculate_ema(self):

        self.df["EMA_9"] = (
            self.df["close"].ewm(
                span=9,
                adjust=False
            ).mean()
        )

        self.df["EMA_20"] = (
            self.df["close"].ewm(
                span=20,
                adjust=False
            ).mean()
        )

        self.df["EMA_50"] = (
            self.df["close"].ewm(
                span=50,
                adjust=False
            ).mean()
        )

        self.df["EMA_200"] = (
            self.df["close"].ewm(
                span=200,
                adjust=False
            ).mean()
        )

        return self.df

    # -------------------------
    # RELATIVE STRENGTH INDEX
    # -------------------------

    def calculate_rsi(self, period=14):

        delta = self.df["close"].diff()

        gain = delta.clip(lower=0)
        loss = -delta.clip(upper=0)

        avg_gain = gain.ewm(
            alpha=1 / period,
            adjust=False,
            min_periods=period
        ).mean()

        avg_loss = loss.ewm(
            alpha=1 / period,
            adjust=False,
            min_periods=period
        ).mean()

        rs = avg_gain / avg_loss

        self.df["RSI"] = 100 - (
            100 / (1 + rs)
        )

        # Handle zero-loss and zero-movement cases.
        self.df.loc[
            (avg_loss == 0) & (avg_gain > 0),
            "RSI"
        ] = 100

        self.df.loc[
            (avg_loss == 0) & (avg_gain == 0),
            "RSI"
        ] = 50

        return self.df

    # -------------------------
    # MACD
    # -------------------------

    def calculate_macd(self):

        ema_12 = self.df["close"].ewm(
            span=12,
            adjust=False
        ).mean()

        ema_26 = self.df["close"].ewm(
            span=26,
            adjust=False
        ).mean()

        self.df["MACD"] = ema_12 - ema_26

        self.df["MACD_SIGNAL"] = (
            self.df["MACD"].ewm(
                span=9,
                adjust=False
            ).mean()
        )

        self.df["MACD_HIST"] = (
            self.df["MACD"] -
            self.df["MACD_SIGNAL"]
        )

        return self.df

    # -------------------------
    # BOLLINGER BANDS
    # -------------------------

    def calculate_bollinger_bands(
        self,
        period=20,
        multiplier=2
    ):

        middle = self.df["close"].rolling(
            window=period
        ).mean()

        std = self.df["close"].rolling(
            window=period
        ).std(ddof=0)

        self.df["BB_MIDDLE"] = middle

        self.df["BB_UPPER"] = (
            middle + multiplier * std
        )

        self.df["BB_LOWER"] = (
            middle - multiplier * std
        )

        return self.df

    # -------------------------
    # AVERAGE TRUE RANGE
    # -------------------------

    def calculate_atr(self, period=14):

        previous_close = self.df["close"].shift(1)

        tr1 = (
            self.df["high"] - self.df["low"]
        )

        tr2 = (
            self.df["high"] - previous_close
        ).abs()

        tr3 = (
            self.df["low"] - previous_close
        ).abs()

        true_range = pd.concat(
            [tr1, tr2, tr3],
            axis=1
        ).max(axis=1)

        self.df["ATR"] = true_range.ewm(
            alpha=1 / period,
            adjust=False,
            min_periods=period
        ).mean()

        return self.df

    # -------------------------
    # VOLUME ANALYSIS
    # -------------------------

    def calculate_volume_average(self, period=20):

        self.df["VOLUME_SMA"] = (
            self.df["volume"].rolling(
                window=period
            ).mean()
        )

        return self.df

    # -------------------------
    # CALCULATE ALL INDICATORS
    # -------------------------

    def calculate_all(self):

        self.calculate_ema()
        self.calculate_rsi()
        self.calculate_macd()
        self.calculate_bollinger_bands()
        self.calculate_atr()
        self.calculate_volume_average()

        return self.df

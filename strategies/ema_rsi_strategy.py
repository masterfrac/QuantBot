
class EMARsiStrategy:

    def generate_signal(self, df):

        if df.empty:
            return "HOLD"

        latest = df.iloc[-1]

        required = [
            "EMA_9",
            "EMA_20",
            "EMA_50",
            "RSI",
            "MACD",
            "MACD_SIGNAL",
            "volume",
            "VOLUME_SMA"
        ]

        if latest[required].isna().any():
            return "HOLD"

        # ======================================
        # BUY CONDITIONS
        # ======================================

        buy_condition = (
            latest["EMA_9"] > latest["EMA_20"]
            and latest["EMA_20"] > latest["EMA_50"]
            and 50 < latest["RSI"] < 70
            and latest["MACD"] > latest["MACD_SIGNAL"]
            and latest["volume"] > latest["VOLUME_SMA"]
        )

        # ======================================
        # SELL CONDITIONS
        # ======================================

        sell_condition = (
            latest["EMA_9"] < latest["EMA_20"]
            and latest["EMA_20"] < latest["EMA_50"]
            and latest["RSI"] < 50
            and latest["MACD"] < latest["MACD_SIGNAL"]
            and latest["volume"] > latest["VOLUME_SMA"]
        )

        # ======================================
        # FINAL SIGNAL
        # ======================================

        if buy_condition:
            return "BUY"

        elif sell_condition:
            return "SELL"

        return "HOLD"

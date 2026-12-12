
import pandas as pd

from risk.risk_manager import RiskManager


class BacktestEngine:

    def __init__(
        self,
        strategy,
        initial_balance=1000.0,
        fee_rate=0.001,
        slippage=0.0005,
        risk_per_trade=0.01,
        assumed_stop_pct=0.02,
        daily_loss_limit=0.03,
        max_drawdown_limit=0.10,
        reward_risk_ratio=2.0
    ):

        self.strategy = strategy
        self.initial_balance = float(initial_balance)
        self.fee_rate = float(fee_rate)
        self.slippage = float(slippage)

        self.risk_manager = RiskManager(
            risk_per_trade=risk_per_trade,
            daily_loss_limit=daily_loss_limit,
            max_drawdown_limit=max_drawdown_limit,
            reward_risk_ratio=reward_risk_ratio,
            stop_loss_pct=assumed_stop_pct
        )

        if self.initial_balance <= 0:
            raise ValueError("Initial balance must be positive")

        if not 0 <= self.fee_rate < 1:
            raise ValueError("Invalid fee rate")

        if not 0 <= self.slippage < 1:
            raise ValueError("Invalid slippage")

    # ==========================================
    # CLOSE POSITION
    # ==========================================

    def _close_position(
        self,
        position,
        reference_exit_price,
        exit_time,
        exit_reason
    ):

        quantity = position["quantity"]

        exit_price = (
            reference_exit_price * (1 - self.slippage)
        )

        gross_proceeds = quantity * exit_price

        exit_fee = gross_proceeds * self.fee_rate

        net_proceeds = gross_proceeds - exit_fee

        # Market PnL before execution costs
        market_pnl = quantity * (
            reference_exit_price
            - position["entry_reference_price"]
        )

        # Actual execution PnL before fees
        execution_pnl = quantity * (
            exit_price - position["entry_price"]
        )

        # Trading fees
        entry_fee = position["entry_fee"]

        total_fees = entry_fee + exit_fee

        # Entry slippage
        entry_slippage = quantity * (
            position["entry_price"]
            - position["entry_reference_price"]
        )

        # Exit slippage
        exit_slippage = quantity * (
            reference_exit_price - exit_price
        )

        total_slippage = (
            entry_slippage + exit_slippage
        )

        # Final net PnL
        net_pnl = execution_pnl - total_fees

        # Accounting verification
        expected_pnl = (
            market_pnl - total_slippage - total_fees
        )

        if abs(net_pnl - expected_pnl) > 1e-7:
            raise ArithmeticError(
                "Trade accounting verification failed"
            )

        trade = {
            "entry_time": position["entry_time"],
            "exit_time": exit_time,

            "entry_reference_price":
                position["entry_reference_price"],

            "entry_price": position["entry_price"],

            "exit_reference_price": reference_exit_price,
            "exit_price": exit_price,

            "stop_loss": position["stop_loss"],
            "take_profit": position["take_profit"],

            "exit_reason": exit_reason,

            "quantity": quantity,

            "market_pnl_before_costs": market_pnl,
            "execution_pnl_before_fees": execution_pnl,

            "entry_fee": entry_fee,
            "exit_fee": exit_fee,
            "total_fees": total_fees,

            "entry_slippage": entry_slippage,
            "exit_slippage": exit_slippage,
            "slippage_cost": total_slippage,

            "pnl": net_pnl,

            # Entry indicator snapshot
            **position["entry_indicators"],

            "result": (
                "WIN" if net_pnl > 0 else "LOSS"
            )
        }

        return trade, net_proceeds

    # ==========================================
    # CHECK STOP LOSS AND TAKE PROFIT
    # ==========================================

    def _check_exit_conditions(self, position, candle):

        open_price = float(candle["open"])
        high_price = float(candle["high"])
        low_price = float(candle["low"])

        stop_loss = position["stop_loss"]
        take_profit = position["take_profit"]

        stop_hit = low_price <= stop_loss
        target_hit = high_price >= take_profit

        # Conservative execution:
        # Stop loss takes priority if both are touched.

        if stop_hit:

            reference_exit = min(
                open_price,
                stop_loss
            )

            return reference_exit, "STOP_LOSS"

        if target_hit:

            reference_exit = max(
                open_price,
                take_profit
            )

            return reference_exit, "TAKE_PROFIT"

        return None, None

    # ==========================================
    # PORTFOLIO VALUATION
    # ==========================================

    def _calculate_equity(
        self,
        cash,
        position,
        close_price
    ):

        if position is None:
            return cash

        estimated_exit = (
            close_price * (1 - self.slippage)
        )

        estimated_proceeds = (
            position["quantity"]
            * estimated_exit
            * (1 - self.fee_rate)
        )

        return cash + estimated_proceeds

    # ==========================================
    # MAIN BACKTEST
    # ==========================================

    def run(self, df):

        data = df.copy().reset_index(drop=True)

        required = [
            "open",
            "high",
            "low",
            "close",
            "volume",
            "EMA_9",
            "EMA_20",
            "EMA_50",
            "RSI",
            "MACD",
            "MACD_SIGNAL",
            "VOLUME_SMA"
        ]

        missing = [
            col for col in required
            if col not in data.columns
        ]

        if missing:
            raise ValueError(
                f"Missing columns: {missing}"
            )

        if len(data) < 2:
            raise ValueError(
                "At least two candles are required"
            )

        # ======================================
        # VALIDATE MARKET DATA
        # ======================================

        price_columns = [
            "open",
            "high",
            "low",
            "close",
            "volume"
        ]

        for col in price_columns:

            data[col] = pd.to_numeric(
                data[col],
                errors="raise"
            )

        if data[price_columns].isna().any().any():

            raise ValueError(
                "Market data contains missing values"
            )

        if not data[price_columns].map(
            lambda value: pd.notna(value) and abs(value) != float("inf")
        ).all().all():

            raise ValueError(
                "Market data contains non-finite values"
            )

        if (
            data[["open", "high", "low", "close"]] <= 0
        ).any().any():

            raise ValueError(
                "Market prices must be positive"
            )

        if (data["volume"] < 0).any():

            raise ValueError(
                "Volume cannot be negative"
            )

        if (
            (data["high"] < data["low"]).any()
            or (
                data["high"]
                < data[["open", "close"]].max(axis=1)
            ).any()
            or (
                data["low"]
                > data[["open", "close"]].min(axis=1)
            ).any()
        ):

            raise ValueError(
                "Invalid OHLC candle"
            )

        if "timestamp" not in data.columns:

            raise ValueError(
                "Timestamp column required for daily risk protection"
            )

        data["timestamp"] = pd.to_datetime(
            data["timestamp"],
            utc=True,
            errors="raise"
        )

        if data["timestamp"].isna().any():

            raise ValueError(
                "Invalid timestamps in market data"
            )

        # ======================================
        # INITIALIZE PORTFOLIO
        # ======================================

        cash = self.initial_balance

        position = None

        trades = []

        equity_curve = [cash]

        self.risk_manager.initialize(cash)

        trading_days = set()

        # ======================================
        # CANDLE-BY-CANDLE SIMULATION
        # ======================================

        for i in range(len(data) - 1):

            current_candle = data.iloc[[i]]

            next_candle = data.iloc[i + 1]

            reference_price = float(
                next_candle["open"]
            )

            close_price = float(
                next_candle["close"]
            )

            execution_time = next_candle["timestamp"]

            # Remember whether a position existed
            # before processing this candle.

            had_position_at_candle_start = (
                position is not None
            )

            # Generate signal using completed candle
            signal = self.strategy.generate_signal(
                current_candle
            )

            if signal not in ("BUY", "SELL", "HOLD"):
                raise ValueError(
                    f"Invalid strategy signal: {signal}"
                )

            # ==================================
            # CURRENT EQUITY
            # ==================================

            current_equity = equity_curve[-1]

            # ==================================
            # DAILY RISK TRACKING
            # ==================================

            trading_day = (
                next_candle["timestamp"].date()
            )

            trading_days.add(trading_day)

            self.risk_manager.update_day(
                trading_day,
                current_equity
            )

            # ==================================
            # CHECK EXISTING POSITION
            # ==================================

            if position is not None:

                exit_reference, exit_reason = (
                    self._check_exit_conditions(
                        position,
                        next_candle
                    )
                )

                # Stop loss or take profit
                if exit_reference is not None:

                    trade, proceeds = self._close_position(
                        position=position,
                        reference_exit_price=exit_reference,
                        exit_time=execution_time,
                        exit_reason=exit_reason
                    )

                    cash += proceeds

                    trades.append(trade)

                    position = None

                # Strategy SELL signal
                elif signal == "SELL":

                    trade, proceeds = self._close_position(
                        position=position,
                        reference_exit_price=reference_price,
                        exit_time=execution_time,
                        exit_reason="SELL_SIGNAL"
                    )

                    cash += proceeds

                    trades.append(trade)

                    position = None

            # ==================================
            # RISK PERMISSION
            # ==================================

            can_trade = (
                self.risk_manager.can_open_trade(
                    current_equity
                )
            )

            # ==================================
            # OPEN NEW POSITION
            # ==================================

            if (
                signal == "BUY"
                and position is None
                and not had_position_at_candle_start
                and can_trade
            ):

                entry_price = (
                    reference_price * (1 + self.slippage)
                )

                exit_levels = (
                    self.risk_manager.calculate_exit_levels(
                        entry_price
                    )
                )

                stop_loss = exit_levels["stop_loss"]

                take_profit = exit_levels["take_profit"]

                quantity = (
                    self.risk_manager.calculate_position_size(
                        equity=current_equity,
                        entry_price=entry_price,
                        stop_loss=stop_loss,
                        fee_rate=self.fee_rate
                    )
                )

                entry_fee = (
                    quantity * entry_price * self.fee_rate
                )

                entry_cost = (
                    quantity * entry_price + entry_fee
                )

                if quantity > 0 and entry_cost <= cash:

                    cash -= entry_cost

                    position = {

                        "entry_reference_price": reference_price,

                        "entry_price": entry_price,

                        "quantity": quantity,

                        "entry_fee": entry_fee,

                        "entry_time": execution_time,

                        "stop_loss": stop_loss,

                        "take_profit": take_profit,

                        # Save indicator snapshot from the
                        # completed signal candle.

                        "entry_indicators": {
                            "entry_EMA_9": float(current_candle.iloc[-1]["EMA_9"]),
                            "entry_EMA_20": float(current_candle.iloc[-1]["EMA_20"]),
                            "entry_EMA_50": float(current_candle.iloc[-1]["EMA_50"]),
                            "entry_RSI": float(current_candle.iloc[-1]["RSI"]),
                            "entry_MACD": float(current_candle.iloc[-1]["MACD"]),
                            "entry_MACD_SIGNAL": float(current_candle.iloc[-1]["MACD_SIGNAL"]),
                            "entry_volume": float(current_candle.iloc[-1]["volume"]),
                            "entry_VOLUME_SMA": float(current_candle.iloc[-1]["VOLUME_SMA"])
                        }
                    }

                    # Check stop and target in entry candle.
                    # Entry occurs at candle open.

                    exit_reference, exit_reason = (
                        self._check_exit_conditions(
                            position,
                            next_candle
                        )
                    )

                    if exit_reference is not None:

                        trade, proceeds = self._close_position(
                            position=position,
                            reference_exit_price=exit_reference,
                            exit_time=execution_time,
                            exit_reason=exit_reason
                        )

                        cash += proceeds

                        trades.append(trade)

                        position = None

            # ==================================
            # UPDATE EQUITY
            # ==================================

            equity = self._calculate_equity(
                cash,
                position,
                close_price
            )

            equity_curve.append(equity)

        # ======================================
        # CLOSE FINAL OPEN POSITION
        # ======================================

        if position is not None:

            final_candle = data.iloc[-1]

            final_reference_price = float(
                final_candle["close"]
            )

            final_time = final_candle["timestamp"]

            trade, proceeds = self._close_position(
                position=position,
                reference_exit_price=final_reference_price,
                exit_time=final_time,
                exit_reason="END_OF_DATA"
            )

            cash += proceeds

            trades.append(trade)

            equity_curve[-1] = cash

        # ======================================
        # TRADE DATAFRAME
        # ======================================

        trade_columns = [
            "entry_time",
            "exit_time",
            "entry_reference_price",
            "entry_price",
            "exit_reference_price",
            "exit_price",
            "stop_loss",
            "take_profit",
            "exit_reason",
            "quantity",
            "market_pnl_before_costs",
            "execution_pnl_before_fees",
            "entry_fee",
            "exit_fee",
            "total_fees",
            "entry_slippage",
            "exit_slippage",
            "slippage_cost",
            "pnl",

            # Entry indicators
            "entry_EMA_9",
            "entry_EMA_20",
            "entry_EMA_50",
            "entry_RSI",
            "entry_MACD",
            "entry_MACD_SIGNAL",
            "entry_volume",
            "entry_VOLUME_SMA",

            "result"
        ]

        trades_df = pd.DataFrame(
            trades,
            columns=trade_columns
        )

        equity = pd.Series(
            equity_curve,
            dtype=float
        )

        # ======================================
        # PERFORMANCE METRICS
        # ======================================

        trade_count = len(trades_df)

        wins = int(
            (trades_df["pnl"] > 0).sum()
        )

        losses = int(
            (trades_df["pnl"] < 0).sum()
        )

        winning_profit = (
            trades_df.loc[
                trades_df["pnl"] > 0,
                "pnl"
            ].sum()
        )

        losing_amount = abs(
            trades_df.loc[
                trades_df["pnl"] < 0,
                "pnl"
            ].sum()
        )

        if losing_amount > 0:

            profit_factor = (
                winning_profit / losing_amount
            )

        elif winning_profit > 0:

            profit_factor = float("inf")

        else:

            profit_factor = 0.0

        win_rate = (
            wins / trade_count * 100
            if trade_count else 0.0
        )

        total_fees = trades_df["total_fees"].sum()

        total_slippage = trades_df["slippage_cost"].sum()

        market_pnl = (
            trades_df["market_pnl_before_costs"].sum()
        )

        execution_pnl = (
            trades_df["execution_pnl_before_fees"].sum()
        )

        net_profit = cash - self.initial_balance

        # ======================================
        # MAXIMUM DRAWDOWN
        # ======================================

        peak = equity.cummax()

        drawdown = (
            equity / peak
        ) - 1

        max_drawdown = (
            abs(drawdown.min()) * 100
        )

        # ======================================
        # ACCOUNTING VERIFICATION
        # ======================================

        if abs(
            trades_df["pnl"].sum() - net_profit
        ) > 1e-6:

            raise ArithmeticError(
                "Trade and portfolio PnL mismatch"
            )

        if abs(
            market_pnl
            - total_slippage
            - total_fees
            - net_profit
        ) > 1e-6:

            raise ArithmeticError(
                "Trading cost reconciliation failed"
            )

        total_return = (
            net_profit / self.initial_balance
        ) * 100

        # ======================================
        # EXIT REASON STATISTICS
        # ======================================

        exit_reasons = (
            trades_df["exit_reason"]
            .value_counts()
            .to_dict()
        )

        # ======================================
        # FINAL METRICS
        # ======================================

        metrics = {

            "initial_balance": self.initial_balance,

            "final_balance": cash,

            "net_profit": net_profit,

            "total_return_pct": total_return,

            "total_trades": trade_count,

            "winning_trades": wins,

            "losing_trades": losses,

            "win_rate_pct": win_rate,

            "winning_trade_pnl": winning_profit,

            "losing_trade_pnl": losing_amount,

            "market_pnl_before_costs": market_pnl,

            "execution_pnl_before_fees": execution_pnl,

            "total_fees": total_fees,

            "total_slippage": total_slippage,

            "profit_factor": profit_factor,

            "max_drawdown_pct": max_drawdown,

            "exit_reasons": exit_reasons,

            "trading_days": len(trading_days)
        }

        return {

            "metrics": metrics,

            "trades": trades_df,

            "equity_curve": equity
        }

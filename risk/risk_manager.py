
class RiskManager:

    def __init__(
        self,
        risk_per_trade=0.01,
        daily_loss_limit=0.03,
        max_drawdown_limit=0.10,
        reward_risk_ratio=2.0,
        stop_loss_pct=0.02
    ):

        self.risk_per_trade = risk_per_trade
        self.daily_loss_limit = daily_loss_limit
        self.max_drawdown_limit = max_drawdown_limit
        self.reward_risk_ratio = reward_risk_ratio
        self.stop_loss_pct = stop_loss_pct

        self.peak_equity = None
        self.day_start_equity = None
        self.current_day = None

        self.validate_config()

    def validate_config(self):

        if not 0 < self.risk_per_trade < 1:
            raise ValueError("Invalid risk per trade")

        if not 0 < self.daily_loss_limit < 1:
            raise ValueError("Invalid daily loss limit")

        if not 0 < self.max_drawdown_limit < 1:
            raise ValueError("Invalid maximum drawdown")

        if self.reward_risk_ratio <= 0:
            raise ValueError("Invalid reward risk ratio")

        if not 0 < self.stop_loss_pct < 1:
            raise ValueError("Invalid stop loss percentage")

    # Initialize risk tracking
    def initialize(self, equity):

        if equity <= 0:
            raise ValueError("Equity must be positive")

        self.peak_equity = equity
        self.day_start_equity = equity

    # Update daily tracking
    def update_day(self, day, equity):

        if self.current_day != day:

            self.current_day = day
            self.day_start_equity = equity

    # Calculate current drawdown
    def calculate_drawdown(self, equity):

        if self.peak_equity is None:
            self.initialize(equity)

        self.peak_equity = max(
            self.peak_equity,
            equity
        )

        return (
            (self.peak_equity - equity)
            / self.peak_equity
        )

    # Check daily loss limit
    def daily_loss_exceeded(self, equity):

        if self.day_start_equity is None:
            self.initialize(equity)

        daily_loss = (
            self.day_start_equity - equity
        ) / self.day_start_equity

        return daily_loss >= self.daily_loss_limit

    # Check maximum drawdown
    def max_drawdown_exceeded(self, equity):

        drawdown = self.calculate_drawdown(equity)

        return drawdown >= self.max_drawdown_limit

    # Determine whether new trades are allowed
    def can_open_trade(self, equity):

        if equity <= 0:
            return False

        if self.daily_loss_exceeded(equity):
            return False

        if self.max_drawdown_exceeded(equity):
            return False

        return True

    # Calculate stop-loss and take-profit
    def calculate_exit_levels(self, entry_price):

        if entry_price <= 0:
            raise ValueError("Entry price must be positive")

        stop_loss = (
            entry_price * (1 - self.stop_loss_pct)
        )

        risk_distance = entry_price - stop_loss

        take_profit = (
            entry_price
            + risk_distance * self.reward_risk_ratio
        )

        return {
            "stop_loss": stop_loss,
            "take_profit": take_profit,
            "risk_distance": risk_distance
        }

    # Calculate position size
    def calculate_position_size(
        self,
        equity,
        entry_price,
        stop_loss,
        fee_rate=0.001
    ):

        if equity <= 0 or entry_price <= 0:
            return 0.0

        if not 0 < stop_loss < entry_price:
            raise ValueError("Invalid stop-loss price")

        if not 0 <= fee_rate < 1:
            raise ValueError("Invalid fee rate")

        risk_amount = (
            equity * self.risk_per_trade
        )

        risk_per_unit = (
            entry_price - stop_loss
        )

        quantity_by_risk = (
            risk_amount / risk_per_unit
        )

        quantity_by_cash = (
            equity /
            (entry_price * (1 + fee_rate))
        )

        quantity = min(
            quantity_by_risk,
            quantity_by_cash
        )

        return quantity


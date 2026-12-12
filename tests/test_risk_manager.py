
from risk.risk_manager import RiskManager


def test_exit_levels():

    risk = RiskManager()

    levels = risk.calculate_exit_levels(100)

    assert levels["stop_loss"] == 98
    assert levels["take_profit"] == 104


def test_position_sizing():

    risk = RiskManager()

    levels = risk.calculate_exit_levels(100)

    quantity = risk.calculate_position_size(
        equity=1000,
        entry_price=100,
        stop_loss=levels["stop_loss"]
    )

    assert quantity == 5


def test_daily_loss_protection():

    risk = RiskManager()

    risk.initialize(1000)

    assert risk.can_open_trade(1000)

    assert not risk.can_open_trade(960)


def test_drawdown_protection():

    risk = RiskManager()

    risk.initialize(1000)

    assert risk.can_open_trade(1000)

    assert not risk.can_open_trade(890)


def test_daily_reset():

    risk = RiskManager()

    risk.initialize(1000)

    risk.update_day("Monday", 1000)

    assert risk.daily_loss_exceeded(960)

    risk.update_day("Tuesday", 960)

    assert not risk.daily_loss_exceeded(960)

# QuantBot — Algorithmic Cryptocurrency Trading System

<p align="center">

**A modular Python-based cryptocurrency trading and backtesting platform.**

Built to explore automated market analysis, technical indicators, trading strategies, risk management, and historical performance evaluation.

[GitHub Repository](https://github.com/masterfrac/QuantBot)

</p>

---

## Overview

QuantBot is a Python-based algorithmic cryptocurrency trading project designed to analyze market data, generate trading signals, manage trading risk, and evaluate strategy performance through historical backtesting.

The project follows a modular architecture, separating exchange connectivity, market data, technical indicators, trading strategies, risk management, and backtesting.

The goal is to develop a systematic trading framework where strategies can be tested, evaluated, and improved using historical market data before considering real-world execution.

## Key Features

- **Exchange Integration:** Binance connectivity for cryptocurrency market data.
- **Historical Market Data:** Download and process OHLCV candlestick data.
- **Technical Indicators:** EMA, RSI, MACD, and volume-based indicators.
- **Trading Strategies:** EMA and RSI-based trading signal generation.
- **Risk Management:** Position sizing, stop-loss, take-profit, and drawdown protection.
- **Backtesting Engine:** Historical trading simulation with portfolio performance tracking.
- **Execution Cost Modeling:** Trading fees and slippage calculations.
- **Performance Analysis:** Win rate, profit factor, maximum drawdown, and trade-level PnL.
- **Automated Testing:** Pytest-based testing for strategy and risk-management components.

## System Architecture

```mermaid
flowchart TD
    A[Binance Exchange] --> B[Market Data Client]
    B --> C[Historical OHLCV Data]
    C --> D[Technical Indicators]
    D --> E[Trading Strategy]
    E --> F[Risk Manager]
    F --> G[Backtesting Engine]
    G --> H[Trade History]
    G --> I[Equity Curve]
    H --> J[Signal Analysis]
    I --> K[Performance Metrics]
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core development |
| Pandas | Market data processing |
| NumPy | Numerical computations |
| CCXT | Exchange connectivity |
| Binance API | Cryptocurrency market data |
| Pytest | Automated testing |
| Git & GitHub | Version control |

## Project Structure

```text
QuantBot/
│
├── analysis/
│   └── signal_analysis.py
│
├── backtesting/
│   ├── __init__.py
│   ├── backtest_engine.py
│   └── run_backtest.py
│
├── config/
│   └── settings.py
│
├── data/
│   ├── market_data.py
│   └── historical datasets
│
├── exchange/
│   ├── binance_client.py
│   └── market_data_client.py
│
├── indicators/
│   └── technical_indicators.py
│
├── risk/
│   └── risk_manager.py
│
├── strategies/
│   └── ema_rsi_strategy.py
│
├── tests/
│   ├── test_indicators.py
│   ├── test_risk_manager.py
│   └── test_strategy.py
│
├── .env.example
├── .gitignore
├── main.py
├── requirements.txt
└── README.md
```

*The structure above describes the main project modules; individual files may evolve as development continues.*

## Trading Strategy

The current strategy uses a combination of Exponential Moving Averages, Relative Strength Index, MACD, and volume confirmation.

### Indicators

- EMA 9
- EMA 20
- EMA 50
- RSI
- MACD
- MACD Signal
- Volume
- Volume SMA

### BUY Conditions

A BUY signal is generated when:

1. EMA 9 > EMA 20.
2. EMA 20 > EMA 50.
3. RSI is between 50 and 70.
4. MACD > MACD Signal.
5. Current volume > Volume SMA.

### SELL Conditions

A SELL signal is generated when:

1. EMA 9 < EMA 20.
2. EMA 20 < EMA 50.
3. RSI < 50.
4. MACD < MACD Signal.
5. Current volume > Volume SMA.

If neither condition is satisfied, the strategy returns HOLD.

## Backtesting Engine

QuantBot includes a historical backtesting engine that simulates trading decisions using historical OHLCV candles.

### Performance Metrics

The engine calculates:

- Initial and final balance
- Net profit and total return
- Total trades
- Winning and losing trades
- Win rate
- Gross market PnL
- Trading fees
- Slippage costs
- Profit factor
- Maximum drawdown
- Exit reason statistics

### Execution Modeling

The backtesting engine accounts for:

- Entry and exit execution prices
- Trading fees
- Entry and exit slippage
- Stop-loss execution
- Take-profit execution
- Position sizing and portfolio equity

Backtesting results are simulations and do not guarantee future trading performance.

## Risk Management

The risk-management module is designed to control exposure and protect portfolio capital.

Current risk-management components include:

- Risk-based position sizing
- Stop-loss calculations
- Take-profit calculations
- Daily loss protection
- Maximum drawdown protection
- Daily risk-limit resets

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/masterfrac/QuantBot.git
```

### 2. Navigate to the project

```bash
cd QuantBot
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 6. Configure environment variables

Create your local `.env` file using `.env.example` as a reference, if provided.

Never commit API keys, passwords, or other private credentials.

### 7. Run QuantBot

```bash
python main.py
```

## Running the Backtest

Execute the historical backtesting module:

```bash
python -m backtesting.run_backtest
```

The engine generates performance metrics and saves trade history and equity-curve output according to its configured paths.

## Running Tests

Run the complete test suite:

```bash
python -m pytest tests/ -v
```

Run individual test modules:

```bash
python -m pytest tests/test_strategy.py -v
```

```bash
python -m pytest tests/test_risk_manager.py -v
```

```bash
python -m pytest tests/test_indicators.py -v
```

## Development Roadmap

The following features are planned for future development:

- [ ] Advanced technical indicator combinations
- [ ] Historical signal performance analysis
- [ ] Strategy parameter optimization
- [ ] Walk-forward backtesting
- [ ] Multi-timeframe market analysis
- [ ] Paper trading integration
- [ ] Advanced portfolio risk management
- [ ] Real-time trading dashboard
- [ ] Advanced trade analytics and reporting

## Project Goals

QuantBot is an ongoing engineering project focused on developing practical skills in:

- Python software engineering
- Financial market data processing
- Algorithmic trading concepts
- Backtesting and statistical evaluation
- Risk management
- Modular software architecture
- Automated testing and version control

## Disclaimer

QuantBot is an educational and experimental software project.

It is not financial advice and does not guarantee profitable trading results. Historical backtesting does not guarantee future performance.

Use paper trading and appropriate testing before considering live execution. Never expose exchange API credentials or enable withdrawal permissions unnecessarily.

---

## Author

**masterfrac**

GitHub: https://github.com/masterfrac

---

⭐ If you find this project interesting, consider starring the repository!
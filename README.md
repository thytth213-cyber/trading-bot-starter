# Trading Bot Starter Kit

A beginner-friendly algorithmic trading project built with [Backtrader](https://www.backtrader.com/). Includes 3 classic strategies, a backtesting runner, and performance metrics — everything you need to start learning algo trading.

> **WARNING:** This is for EDUCATION and PAPER TRADING only. Do NOT trade real money until you deeply understand what you're doing. Most algo traders lose money.

---

## Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Run your first backtest

```bash
# Compare all 3 strategies on Apple stock
python run_backtest.py

# Test on Bitcoin
python run_backtest.py --ticker BTC-USD

# Test on Tesla with $50k starting capital
python run_backtest.py --ticker TSLA --cash 50000

# Run only one strategy
python run_backtest.py --strategy ma_crossover
python run_backtest.py --strategy rsi
python run_backtest.py --strategy bollinger
```

### 3. Read the output

The runner will show you:
- Every buy/sell signal and execution
- Trade-by-trade profit/loss
- **Key metrics**: Sharpe Ratio, Max Drawdown, Win Rate, Profit Factor
- A comparison table if running all strategies
- Charts saved to `results/` folder

---

## Strategies Included

### 1. Moving Average Crossover (`strategies/ma_crossover.py`)
The classic trend-following strategy.
- **BUY** when the 20-day MA crosses above the 50-day MA
- **SELL** when the 20-day MA crosses below the 50-day MA
- Best in: trending markets
- Worst in: sideways/choppy markets

### 2. RSI Mean Reversion (`strategies/rsi_mean_reversion.py`)
A contrarian strategy betting on price reversals.
- **BUY** when RSI drops below 30 (oversold)
- **SELL** when RSI rises above 70 (overbought)
- Best in: range-bound markets
- Worst in: strong trends (catches falling knives)

### 3. Bollinger Bands (`strategies/bollinger_bands.py`)
A volatility-based mean reversion strategy.
- **BUY** when price drops below the lower Bollinger Band
- **SELL** when price rises above the upper Bollinger Band
- Best in: markets with regular oscillations
- Worst in: breakout/trending markets

---

## Project Structure

```
trading-bot-starter/
├── run_backtest.py              # Main runner — start here
├── requirements.txt             # Python dependencies
├── strategies/
│   ├── ma_crossover.py          # Strategy 1: Moving Average Crossover
│   ├── rsi_mean_reversion.py    # Strategy 2: RSI Mean Reversion
│   └── bollinger_bands.py       # Strategy 3: Bollinger Bands
├── utils/
│   └── data_fetcher.py          # Downloads & caches market data
├── data/                        # Cached market data (auto-generated)
└── results/                     # Saved charts (auto-generated)
```

---

## Key Metrics Explained

| Metric | What It Means | Good Value |
|--------|--------------|------------|
| **Sharpe Ratio** | Return per unit of risk. Higher = better risk-adjusted returns | > 1.0 |
| **Max Drawdown** | Largest peak-to-trough drop. How bad can it get? | < 20% |
| **Win Rate** | Percentage of trades that were profitable | > 50% |
| **Profit Factor** | Gross profits / Gross losses | > 1.5 |
| **Total Return** | Overall profit/loss percentage | Beat buy-and-hold |

---

## How to Add Your Own Strategy

1. Create a new file in `strategies/` (copy an existing one as a template)
2. Subclass `bt.Strategy` and implement `__init__()` and `next()`
3. Register it in `run_backtest.py` in the `STRATEGIES` dict:

```python
STRATEGIES = {
    # ... existing strategies ...
    "my_strategy": {
        "class": MyStrategy,
        "name": "My Custom Strategy",
        "description": "Does something clever",
    },
}
```

4. Run it: `python run_backtest.py --strategy my_strategy`

---

## Tickers to Try

| Ticker | Asset | Notes |
|--------|-------|-------|
| `AAPL` | Apple | Stable, trending stock |
| `TSLA` | Tesla | Volatile, big swings |
| `SPY` | S&P 500 ETF | The market benchmark |
| `BTC-USD` | Bitcoin | Crypto, very volatile |
| `ETH-USD` | Ethereum | Crypto |
| `MSFT` | Microsoft | Stable tech stock |
| `NVDA` | NVIDIA | High growth, volatile |
| `GLD` | Gold ETF | Safe haven asset |

---

## Next Steps (Your Learning Path)

1. **Run all 3 strategies** on different tickers and compare results
2. **Modify parameters** — change MA periods, RSI thresholds, Bollinger widths
3. **Add a stop-loss** — modify a strategy to sell if price drops X% from buy price
4. **Combine strategies** — create a strategy that uses RSI + Bollinger Bands together
5. **Add more indicators** — Backtrader has MACD, Stochastic, ATR, and many more built in
6. **Try different timeframes** — change `--period` to `1y`, `5y`, `max`
7. **Paper trade** — when you're confident, try [Alpaca](https://alpaca.markets/) for paper trading with real-time data
8. **Read** — *"Machine Learning for Algorithmic Trading"* by Stefan Jansen

---

## Resources

- [Backtrader Docs](https://www.backtrader.com/docu/)
- [Backtrader Community](https://community.backtrader.com/)
- [yfinance Docs](https://github.com/ranaroussi/yfinance)
- [Investopedia](https://www.investopedia.com/) — learn any trading concept
- [QuantConnect](https://www.quantconnect.com/) — cloud-based algo trading platform
- [Alpaca](https://alpaca.markets/) — free paper & live trading API
- [r/algotrading](https://www.reddit.com/r/algotrading/) — Reddit community

---

## Disclaimer

This software is for **educational purposes only**. It is not financial advice. Trading involves substantial risk of loss. Past performance (including backtesting results) does not guarantee future results. Always paper trade first and never risk money you can't afford to lose.

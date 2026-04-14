#!/usr/bin/env python3
"""
Backtest Runner
===============
Run any strategy against any ticker and see detailed performance metrics.

Usage:
    python run_backtest.py                          # Run all strategies on AAPL
    python run_backtest.py --ticker BTC-USD         # Run on Bitcoin
    python run_backtest.py --strategy ma_crossover  # Run only MA Crossover
    python run_backtest.py --ticker TSLA --cash 50000 --strategy rsi

Examples:
    # Test Moving Average Crossover on Tesla with $50k starting capital
    python run_backtest.py --ticker TSLA --cash 50000 --strategy ma_crossover

    # Test all strategies on Bitcoin over 2 years
    python run_backtest.py --ticker BTC-USD --period 2y

    # Test RSI strategy on Apple with custom parameters
    python run_backtest.py --ticker AAPL --strategy rsi
"""

import argparse
import os
import sys

import backtrader as bt
import matplotlib

matplotlib.use("Agg")  # Non-interactive backend for saving plots

from strategies.ma_crossover import MovingAverageCrossover
from strategies.rsi_mean_reversion import RSIMeanReversion
from strategies.bollinger_bands import BollingerBands
from utils.data_fetcher import fetch_data


# ============================================================
# STRATEGY REGISTRY — add new strategies here
# ============================================================
STRATEGIES = {
    "ma_crossover": {
        "class": MovingAverageCrossover,
        "name": "Moving Average Crossover",
        "description": "Buy when fast MA crosses above slow MA, sell on cross below",
    },
    "rsi": {
        "class": RSIMeanReversion,
        "name": "RSI Mean Reversion",
        "description": "Buy when RSI is oversold (<30), sell when overbought (>70)",
    },
    "bollinger": {
        "class": BollingerBands,
        "name": "Bollinger Bands",
        "description": "Buy below lower band, sell above upper band",
    },
}


def run_backtest(
    strategy_key: str,
    ticker: str = "AAPL",
    cash: float = 100000.0,
    commission: float = 0.001,
    period: str = "2y",
    plot: bool = True,
):
    """
    Run a single backtest and print results.

    Args:
        strategy_key: Key from STRATEGIES dict
        ticker: Stock/crypto ticker symbol
        cash: Starting capital
        commission: Commission per trade (0.001 = 0.1%)
        period: Historical data period
        plot: Whether to save a chart
    """
    strategy_info = STRATEGIES[strategy_key]
    strategy_class = strategy_info["class"]

    print("=" * 70)
    print(f"  STRATEGY: {strategy_info['name']}")
    print(f"  {strategy_info['description']}")
    print(f"  TICKER: {ticker} | CASH: ${cash:,.2f} | COMMISSION: {commission*100:.1f}%")
    print("=" * 70)

    # ---- 1. Fetch data ----
    df = fetch_data(ticker, period=period)
    data = bt.feeds.PandasData(dataname=df)

    # ---- 2. Set up the backtest engine (Cerebro) ----
    cerebro = bt.Cerebro()
    cerebro.addstrategy(strategy_class)
    cerebro.adddata(data)
    cerebro.broker.setcash(cash)
    cerebro.broker.setcommission(commission=commission)

    # Add analyzers for performance metrics
    cerebro.addanalyzer(bt.analyzers.SharpeRatio, _name="sharpe", riskfreerate=0.05)
    cerebro.addanalyzer(bt.analyzers.DrawDown, _name="drawdown")
    cerebro.addanalyzer(bt.analyzers.TradeAnalyzer, _name="trades")
    cerebro.addanalyzer(bt.analyzers.Returns, _name="returns")

    # ---- 3. Run the backtest ----
    starting_value = cerebro.broker.getvalue()
    print(f"\n  Starting Portfolio Value: ${starting_value:,.2f}")

    results = cerebro.run()
    strat = results[0]

    ending_value = cerebro.broker.getvalue()
    profit = ending_value - starting_value
    pct_return = (profit / starting_value) * 100

    # ---- 4. Print performance metrics ----
    print(f"\n  Ending Portfolio Value:   ${ending_value:,.2f}")
    print(f"  Total Profit/Loss:       ${profit:,.2f} ({pct_return:+.2f}%)")

    # Sharpe Ratio
    sharpe = strat.analyzers.sharpe.get_analysis()
    sharpe_ratio = sharpe.get("sharperatio", None)
    print(f"\n  Sharpe Ratio: {sharpe_ratio:.3f}" if sharpe_ratio else "\n  Sharpe Ratio: N/A")

    # Max Drawdown
    drawdown = strat.analyzers.drawdown.get_analysis()
    print(f"  Max Drawdown: {drawdown.max.drawdown:.2f}%")
    print(f"  Max Drawdown $: ${drawdown.max.moneydown:,.2f}")

    # Trade Statistics
    trades = strat.analyzers.trades.get_analysis()
    total_trades = trades.get("total", {}).get("total", 0)
    print(f"\n  Total Trades: {total_trades}")

    if total_trades > 0:
        won = trades.get("won", {}).get("total", 0)
        lost = trades.get("lost", {}).get("total", 0)
        win_rate = (won / total_trades) * 100 if total_trades > 0 else 0
        print(f"  Won: {won} | Lost: {lost} | Win Rate: {win_rate:.1f}%")

        avg_win = trades.get("won", {}).get("pnl", {}).get("average", 0)
        avg_loss = trades.get("lost", {}).get("pnl", {}).get("average", 0)
        print(f"  Avg Win: ${avg_win:,.2f} | Avg Loss: ${avg_loss:,.2f}")

        if avg_loss != 0:
            profit_factor = abs(avg_win * won) / abs(avg_loss * lost) if lost > 0 else float("inf")
            print(f"  Profit Factor: {profit_factor:.2f}")

    # ---- 5. Save chart ----
    if plot:
        os.makedirs("results", exist_ok=True)
        chart_path = os.path.join("results", f"{strategy_key}_{ticker}.png")
        try:
            fig = cerebro.plot(style="candlestick", volume=True, iplot=False)[0][0]
            fig.set_size_inches(16, 10)
            fig.savefig(chart_path, dpi=150, bbox_inches="tight")
            print(f"\n  Chart saved to: {chart_path}")
        except Exception as e:
            print(f"\n  Could not save chart: {e}")

    print("\n" + "=" * 70 + "\n")

    return {
        "strategy": strategy_info["name"],
        "ticker": ticker,
        "starting_value": starting_value,
        "ending_value": ending_value,
        "profit": profit,
        "pct_return": pct_return,
        "sharpe_ratio": sharpe_ratio,
        "max_drawdown": drawdown.max.drawdown,
        "total_trades": total_trades,
    }


def compare_strategies(ticker: str = "AAPL", cash: float = 100000.0, period: str = "2y"):
    """Run all strategies on the same ticker and compare results."""
    print("\n" + "#" * 70)
    print(f"  COMPARING ALL STRATEGIES ON {ticker}")
    print(f"  Starting Capital: ${cash:,.2f} | Period: {period}")
    print("#" * 70 + "\n")

    results = []
    for key in STRATEGIES:
        result = run_backtest(key, ticker=ticker, cash=cash, period=period, plot=True)
        results.append(result)

    # Print comparison table
    print("\n" + "=" * 70)
    print("  COMPARISON SUMMARY")
    print("=" * 70)
    print(f"  {'Strategy':<30} {'Return':>10} {'Sharpe':>10} {'Drawdown':>10} {'Trades':>8}")
    print("-" * 70)

    for r in results:
        sharpe_str = f"{r['sharpe_ratio']:.3f}" if r["sharpe_ratio"] else "N/A"
        print(
            f"  {r['strategy']:<30} "
            f"{r['pct_return']:>+9.2f}% "
            f"{sharpe_str:>10} "
            f"{r['max_drawdown']:>9.2f}% "
            f"{r['total_trades']:>8}"
        )

    print("=" * 70)

    # Determine winner
    best = max(results, key=lambda x: x["pct_return"])
    print(f"\n  BEST PERFORMER: {best['strategy']} ({best['pct_return']:+.2f}%)")
    print()

    return results


# ============================================================
# CLI
# ============================================================
def main():
    parser = argparse.ArgumentParser(
        description="Trading Bot Backtester",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run_backtest.py                              # Compare all strategies on AAPL
  python run_backtest.py --ticker BTC-USD             # Compare all on Bitcoin
  python run_backtest.py --strategy ma_crossover      # Run only MA Crossover
  python run_backtest.py --ticker TSLA --cash 50000   # Tesla with $50k
        """,
    )
    parser.add_argument(
        "--ticker", default="AAPL", help="Stock/crypto ticker (default: AAPL)"
    )
    parser.add_argument(
        "--strategy",
        choices=list(STRATEGIES.keys()),
        default=None,
        help="Run a specific strategy (default: run all and compare)",
    )
    parser.add_argument(
        "--cash", type=float, default=100000, help="Starting capital (default: 100000)"
    )
    parser.add_argument(
        "--commission",
        type=float,
        default=0.001,
        help="Commission rate (default: 0.001 = 0.1%%)",
    )
    parser.add_argument(
        "--period", default="2y", help="Data period (default: 2y)"
    )
    parser.add_argument(
        "--no-plot", action="store_true", help="Disable chart generation"
    )

    args = parser.parse_args()

    if args.strategy:
        run_backtest(
            args.strategy,
            ticker=args.ticker,
            cash=args.cash,
            commission=args.commission,
            period=args.period,
            plot=not args.no_plot,
        )
    else:
        compare_strategies(
            ticker=args.ticker,
            cash=args.cash,
            period=args.period,
        )


if __name__ == "__main__":
    main()

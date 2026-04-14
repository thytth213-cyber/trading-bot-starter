"""
Strategy 1: Moving Average Crossover
=====================================
The classic beginner strategy.

HOW IT WORKS:
- Uses two moving averages: a fast one (short period) and a slow one (long period)
- BUY when the fast MA crosses ABOVE the slow MA (bullish signal)
- SELL when the fast MA crosses BELOW the slow MA (bearish signal)

WHY IT WORKS (sometimes):
- Captures trends: when price momentum shifts, shorter averages react faster
- Filters noise: moving averages smooth out daily fluctuations

WHY IT FAILS (often):
- In sideways/choppy markets, you get whipsawed (buy high, sell low repeatedly)
- Signals are lagging — by the time MAs cross, the move may be mostly over

PARAMETERS TO EXPERIMENT WITH:
- fast_period: 10, 20, 50 (shorter = more sensitive, more trades)
- slow_period: 50, 100, 200 (longer = smoother, fewer trades)
"""

import backtrader as bt


class MovingAverageCrossover(bt.Strategy):
    """
    Moving Average Crossover Strategy.
    
    Buy when fast SMA crosses above slow SMA.
    Sell when fast SMA crosses below slow SMA.
    """

    params = (
        ("fast_period", 20),   # Fast moving average period
        ("slow_period", 50),   # Slow moving average period
        ("stake", 100),        # Number of shares per trade
        ("printlog", True),    # Print trade logs
    )

    def __init__(self):
        # Calculate moving averages
        self.fast_ma = bt.indicators.SimpleMovingAverage(
            self.data.close, period=self.params.fast_period
        )
        self.slow_ma = bt.indicators.SimpleMovingAverage(
            self.data.close, period=self.params.slow_period
        )

        # Crossover indicator: +1 when fast crosses above slow, -1 when below
        self.crossover = bt.indicators.CrossOver(self.fast_ma, self.slow_ma)

        # Track orders and trades
        self.order = None
        self.buy_price = None
        self.buy_comm = None

    def log(self, txt, dt=None):
        """Logging function."""
        if self.params.printlog:
            dt = dt or self.datas[0].datetime.date(0)
            print(f"[{dt.isoformat()}] {txt}")

    def notify_order(self, order):
        """Called when an order changes state."""
        if order.status in [order.Submitted, order.Accepted]:
            return  # Order is pending, nothing to do

        if order.status in [order.Completed]:
            if order.isbuy():
                self.log(
                    f"BUY EXECUTED | Price: ${order.executed.price:.2f} | "
                    f"Cost: ${order.executed.value:.2f} | Comm: ${order.executed.comm:.2f}"
                )
                self.buy_price = order.executed.price
                self.buy_comm = order.executed.comm
            else:
                self.log(
                    f"SELL EXECUTED | Price: ${order.executed.price:.2f} | "
                    f"Cost: ${order.executed.value:.2f} | Comm: ${order.executed.comm:.2f}"
                )

        elif order.status in [order.Canceled, order.Margin, order.Rejected]:
            self.log("Order Canceled/Margin/Rejected")

        self.order = None

    def notify_trade(self, trade):
        """Called when a trade is closed."""
        if not trade.isclosed:
            return
        self.log(f"TRADE PROFIT | Gross: ${trade.pnl:.2f} | Net: ${trade.pnlcomm:.2f}")

    def next(self):
        """Called on each new bar (each day of data)."""
        # Don't do anything if we have a pending order
        if self.order:
            return

        # Check if we are in the market
        if not self.position:
            # We are NOT in the market — look for buy signal
            if self.crossover > 0:  # Fast MA crossed above slow MA
                self.log(f"BUY SIGNAL | Close: ${self.data.close[0]:.2f}")
                self.order = self.buy(size=self.params.stake)
        else:
            # We ARE in the market — look for sell signal
            if self.crossover < 0:  # Fast MA crossed below slow MA
                self.log(f"SELL SIGNAL | Close: ${self.data.close[0]:.2f}")
                self.order = self.sell(size=self.params.stake)

    def stop(self):
        """Called when the backtest ends."""
        self.log(
            f"(Fast MA: {self.params.fast_period}, Slow MA: {self.params.slow_period}) "
            f"Ending Value: ${self.broker.getvalue():.2f}"
        )

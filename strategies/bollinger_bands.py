"""
Strategy 3: Bollinger Bands
============================
A volatility-based strategy that trades when price moves to extremes.

HOW IT WORKS:
- Bollinger Bands = a moving average with upper/lower bands at N standard deviations
- When price touches the LOWER band, it's considered oversold → BUY
- When price touches the UPPER band, it's considered overbought → SELL
- The bands widen in volatile markets and narrow in calm markets

WHY IT WORKS (sometimes):
- Price tends to stay within the bands ~95% of the time (2 std devs)
- Touching a band often signals a short-term reversal
- The adaptive width makes it responsive to changing volatility

WHY IT FAILS (often):
- In strong trends, price can "walk the band" — staying at the upper/lower band
- Breakouts through bands can signal continuation, not reversal

PARAMETERS TO EXPERIMENT WITH:
- bb_period: 20 (standard), try 10-30
- bb_dev: 2.0 (standard), try 1.5-2.5 (wider = fewer signals)
"""

import backtrader as bt


class BollingerBands(bt.Strategy):
    """
    Bollinger Bands Mean Reversion Strategy.
    
    Buy when price crosses below the lower band.
    Sell when price crosses above the upper band.
    """

    params = (
        ("bb_period", 20),     # Bollinger Bands period
        ("bb_dev", 2.0),       # Number of standard deviations
        ("stake", 100),        # Number of shares per trade
        ("printlog", True),    # Print trade logs
    )

    def __init__(self):
        # Calculate Bollinger Bands
        self.boll = bt.indicators.BollingerBands(
            self.data.close,
            period=self.params.bb_period,
            devfactor=self.params.bb_dev,
        )

        # Track orders
        self.order = None

    def log(self, txt, dt=None):
        """Logging function."""
        if self.params.printlog:
            dt = dt or self.datas[0].datetime.date(0)
            print(f"[{dt.isoformat()}] {txt}")

    def notify_order(self, order):
        """Called when an order changes state."""
        if order.status in [order.Submitted, order.Accepted]:
            return

        if order.status in [order.Completed]:
            if order.isbuy():
                self.log(f"BUY EXECUTED | Price: ${order.executed.price:.2f}")
            else:
                self.log(f"SELL EXECUTED | Price: ${order.executed.price:.2f}")

        elif order.status in [order.Canceled, order.Margin, order.Rejected]:
            self.log("Order Canceled/Margin/Rejected")

        self.order = None

    def notify_trade(self, trade):
        """Called when a trade is closed."""
        if not trade.isclosed:
            return
        self.log(f"TRADE PROFIT | Gross: ${trade.pnl:.2f} | Net: ${trade.pnlcomm:.2f}")

    def next(self):
        """Called on each new bar."""
        if self.order:
            return

        if not self.position:
            # Not in market — buy if price drops below lower band
            if self.data.close[0] < self.boll.lines.bot[0]:
                self.log(
                    f"BUY SIGNAL (Below Lower Band) | "
                    f"Close: ${self.data.close[0]:.2f} | "
                    f"Lower Band: ${self.boll.lines.bot[0]:.2f}"
                )
                self.order = self.buy(size=self.params.stake)
        else:
            # In market — sell if price rises above upper band
            if self.data.close[0] > self.boll.lines.top[0]:
                self.log(
                    f"SELL SIGNAL (Above Upper Band) | "
                    f"Close: ${self.data.close[0]:.2f} | "
                    f"Upper Band: ${self.boll.lines.top[0]:.2f}"
                )
                self.order = self.sell(size=self.params.stake)

    def stop(self):
        """Called when the backtest ends."""
        self.log(
            f"(BB Period: {self.params.bb_period}, BB Dev: {self.params.bb_dev}) "
            f"Ending Value: ${self.broker.getvalue():.2f}"
        )

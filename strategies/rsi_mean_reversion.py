"""
Strategy 2: RSI Mean Reversion
================================
A contrarian strategy that bets on prices reverting to their mean.

HOW IT WORKS:
- RSI (Relative Strength Index) measures how overbought or oversold a stock is
- RSI ranges from 0 to 100
- BUY when RSI drops below oversold level (default 30) — stock is "too cheap"
- SELL when RSI rises above overbought level (default 70) — stock is "too expensive"

WHY IT WORKS (sometimes):
- Markets tend to overreact — extreme moves often partially reverse
- Works well in range-bound markets where prices oscillate

WHY IT FAILS (often):
- In strong trends, "oversold" can stay oversold for a long time (falling knife)
- You're buying dips that might keep dipping

PARAMETERS TO EXPERIMENT WITH:
- rsi_period: 14 (standard), 7 (more sensitive), 21 (smoother)
- oversold: 20-35 (lower = fewer but stronger signals)
- overbought: 65-80 (higher = fewer but stronger signals)
"""

import backtrader as bt


class RSIMeanReversion(bt.Strategy):
    """
    RSI Mean Reversion Strategy.
    
    Buy when RSI drops below oversold threshold.
    Sell when RSI rises above overbought threshold.
    """

    params = (
        ("rsi_period", 14),    # RSI calculation period
        ("oversold", 30),      # Buy when RSI drops below this
        ("overbought", 70),    # Sell when RSI rises above this
        ("stake", 100),        # Number of shares per trade
        ("printlog", True),    # Print trade logs
    )

    def __init__(self):
        # Calculate RSI
        self.rsi = bt.indicators.RelativeStrengthIndex(
            self.data.close, period=self.params.rsi_period
        )

        # Track orders
        self.order = None
        self.buy_price = None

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
                self.log(
                    f"BUY EXECUTED | Price: ${order.executed.price:.2f} | "
                    f"RSI: {self.rsi[0]:.1f}"
                )
                self.buy_price = order.executed.price
            else:
                self.log(
                    f"SELL EXECUTED | Price: ${order.executed.price:.2f} | "
                    f"RSI: {self.rsi[0]:.1f}"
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
        """Called on each new bar."""
        if self.order:
            return

        if not self.position:
            # Not in market — buy if RSI is oversold
            if self.rsi[0] < self.params.oversold:
                self.log(
                    f"BUY SIGNAL (Oversold) | Close: ${self.data.close[0]:.2f} | "
                    f"RSI: {self.rsi[0]:.1f}"
                )
                self.order = self.buy(size=self.params.stake)
        else:
            # In market — sell if RSI is overbought
            if self.rsi[0] > self.params.overbought:
                self.log(
                    f"SELL SIGNAL (Overbought) | Close: ${self.data.close[0]:.2f} | "
                    f"RSI: {self.rsi[0]:.1f}"
                )
                self.order = self.sell(size=self.params.stake)

    def stop(self):
        """Called when the backtest ends."""
        self.log(
            f"(RSI Period: {self.params.rsi_period}, "
            f"Oversold: {self.params.oversold}, Overbought: {self.params.overbought}) "
            f"Ending Value: ${self.broker.getvalue():.2f}"
        )

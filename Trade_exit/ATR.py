import numpy as np
import pandas as pd


def atr(high, low, close, period=14):
    high = pd.Series(high)
    low = pd.Series(low)
    close = pd.Series(close)
    high_low = high - low
    high_close = (high - close.shift()).abs()
    low_close = (low - close.shift()).abs()

    tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
    return tr.rolling(period).mean().to_numpy()


class ATR:
    def __init__(self, strategy, rr_ratio, atr_multiplier=2, period=14):
        self.strategy = strategy
        self.rr_ratio = rr_ratio
        self.atr_multiplier = atr_multiplier
        self.period = period

    def tp_sl(self, direction):
        atr_values = atr(self.strategy.data.High,self.strategy.data.Low, self.strategy.data.Close,self.period)
        atr_ = atr_values[-1]
        entry_price = self.strategy.data.Close[-1]

        # --- Guard conditions ---
        if atr_ is None or np.isnan(atr_):
            return None, None
        if entry_price <= 0 or np.isnan(entry_price):
            return None, None

        # Risk based on ATR
        risk = atr_ * self.atr_multiplier

        if direction.lower() == 'buy':
            stop_loss = entry_price - risk
            take_profit = entry_price + (risk * self.rr_ratio)
        elif direction.lower() == 'sell':
            stop_loss = entry_price + risk
            take_profit = entry_price - (risk * self.rr_ratio)
        else:
            raise ValueError("Invalid direction. Must be 'buy' or 'sell'.")

        # Validate prices
        if stop_loss <= 0 or take_profit <= 0:
            return None, None

        return stop_loss, take_profit
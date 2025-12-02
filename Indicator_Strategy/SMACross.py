import math
from backtesting import Strategy
from backtesting.test import SMA
from backtesting.lib import crossover
from Position_size.Equal import equal
from Trade_exit.ATR import ATR


class SmaCross(Strategy):
    # Strategy parameters
    initial_risk = 0.01
    n1 = 7
    n2 = 50
    rr_ratio = 1.5
    atr_multiplier = 2
    period = 10

    def init(self):
        # Indicators
        self.sma_s = self.I(SMA, self.data.Close, self.n1)
        self.sma_l = self.I(SMA, self.data.Close, self.n2)

        # Risk Management
        self.risk_management = equal(self, initial_risk=self.initial_risk)

        # Trade Management (TP/SL using ATR)
        self.trade_management = ATR(
            self,
            rr_ratio=self.rr_ratio,
            atr_multiplier=self.atr_multiplier,
            period=self.period
        )

    def next(self):
        # --- BUY Signal ---
        if crossover(self.sma_s, self.sma_l):
            if not self.position or self.position.is_short:
                if self.position.is_short:
                    self.position.close()

                risk_per_trade = self.risk_management.risk_per_trade()
                if risk_per_trade > 0:
                    stop_loss, take_profit = self.trade_management.tp_sl(direction="buy")
                    if stop_loss is None or take_profit is None:
                        return 

                    stop_loss_perc = (self.data.Close[-1] - stop_loss) / self.data.Close[-1]
                    if stop_loss_perc <= 0:
                        return

                    qty = math.ceil((risk_per_trade / stop_loss_perc) / self.data.Close[-1])
                    self.buy(size=qty, sl=stop_loss, tp=take_profit)

        # --- SELL Signal ---
        elif crossover(self.sma_l, self.sma_s):
            if not self.position or self.position.is_long:
                if self.position.is_long:
                    self.position.close()

                risk_per_trade = self.risk_management.risk_per_trade()
                if risk_per_trade > 0:
                    stop_loss, take_profit = self.trade_management.tp_sl(direction="sell")
                    if stop_loss is None or take_profit is None:
                        return

                    stop_loss_perc = (stop_loss - self.data.Close[-1]) / self.data.Close[-1]
                    if stop_loss_perc <= 0:
                        return

                    qty = math.ceil((risk_per_trade / stop_loss_perc) / self.data.Close[-1])
                    self.sell(size=qty, sl=stop_loss, tp=take_profit)
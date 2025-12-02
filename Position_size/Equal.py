class equal:
    def __init__(self, strategy, initial_risk=0.01):
        self.strategy = strategy
        self.initial_cash = strategy._broker._cash
        self.initial_risk = initial_risk
    
    def risk_per_trade(self):
        return self.initial_cash * self.initial_risk
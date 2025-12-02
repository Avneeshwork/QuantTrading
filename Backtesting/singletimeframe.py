import os
import pandas as pd
import traceback
from backtesting import Backtest
from Indicator_Strategy.SMACross import SmaCross
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
class Backtester:
    def __init__(self, strategy, csv_file, cash=100000, commission=0.005):
        script_dir = os.path.dirname(os.path.abspath(__file__))
        self.file_path = os.path.join(script_dir, "../Database", csv_file)
        self.cash = cash
        self.commission = commission
        self.signal = strategy

    def load_data(self):
        data = pd.read_csv(self.file_path)
        if "Date" in data.columns:
            data["Date"] = pd.to_datetime(data["Date"])
            data.set_index("Date", inplace=True)

        # Standardize column names (capitalize -> Open, High, Low, Close, Volume)
        data.rename(columns=lambda x: x.capitalize(), inplace=True)

        # Check required OHLC columns
        required_cols = {"Open", "High", "Low", "Close"}
        if not required_cols.issubset(set(data.columns)):
            raise ValueError(f"CSV must contain columns: {required_cols}, found {data.columns}")

        return data

    def run(self):
        try:
            data = self.load_data()
            bt = Backtest(
                data,
                self.signal,
                cash=self.cash,
                commission=self.commission,
                exclusive_orders=True
            )
            stats = bt.run()
            bt.plot()
            print(stats)
            return stats

        except FileNotFoundError:
            print(f"Error: File {self.file_path} not found.")
        except Exception as e:
            print(f"Error running backtest: {e}")
            traceback.print_exc()
            raise


if __name__ == "__main__":
    backtester = Backtester(
        SmaCross,
        csv_file="intu.csv",
        cash=10000,
        commission=0.005
    )
    backtester.run()
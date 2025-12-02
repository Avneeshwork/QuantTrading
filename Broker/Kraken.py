import time
import pandas as pd
import requests
import urllib.parse
import hashlib
import hmac
import base64
import os
import sys
from datetime import datetime

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
from Avni.Requirements.api_detail import API_Keys, API_secret, API_Url

class KrakenWrapper:
    def __init__(self):
        self.api_key = API_Keys["kraken"]
        self.api_secret = API_secret["kraken"]
        self.base_url = API_Url["kraken"]

    def get_kraken_signature(self, urlpath, data):
        postdata = urllib.parse.urlencode(data)
        encoded = (str(data['nonce']) + postdata).encode()
        message = urlpath.encode() + hashlib.sha256(encoded).digest()
        mac = hmac.new(base64.b64decode(self.api_secret), message, hashlib.sha512)
        return base64.b64encode(mac.digest()).decode()

    def kraken_request(self, url_path, data):
        headers = {
            'API-Key': self.api_key,
            'API-Sign': self.get_kraken_signature(url_path, data)
        }
        response = requests.post(self.base_url + url_path, headers=headers, data=data)
        response.raise_for_status()
        return response.json()

    def get_balance(self):
        return self.kraken_request('/0/private/Balance', {'nonce': str(int(time.time() * 1000))})

    def trade_balance(self):
        return self.kraken_request('/0/private/TradeBalance', {
            'nonce': str(int(time.time() * 1000)),
            'asset': 'USD'
        })

    def open_orders(self):
        return self.kraken_request('/0/private/OpenOrders', {
            'nonce': str(int(time.time() * 1000)),
            'trades': True
        })

    def close_orders(self):
        return self.kraken_request('/0/private/ClosedOrders', {
            'nonce': str(int(time.time() * 1000)),
            'trades': True
        })

    def trade_history(self):
        return self.kraken_request('/0/private/TradesHistory', {
            'nonce': str(int(time.time() * 1000)),
            'trades': True
        })

    def add_trade(self, pair, volume, price):
        return self.kraken_request('/0/private/AddOrder', {
            'nonce': str(int(time.time() * 1000)),
            'ordertype': 'limit',
            'type': 'buy',
            'volume': volume,
            'pair': pair,
            'price': price
        })

    def cancel_all_orders(self):
        return self.kraken_request('/0/private/CancelAll', {
            'nonce': str(int(time.time() * 1000))
        })

    def current_price(self, pair):
        response = requests.get(self.base_url + f'/0/public/Ticker?pair={pair}')
        response.raise_for_status()
        return response.json()['result'][list(response.json()['result'].keys())[0]]['c'][0]

    def fetch_ohlcv(self, symbol, interval, since=None):
        params = {'pair': symbol, 'interval': interval}
        if since:
            params['since'] = since
        response = requests.get(self.base_url + '/0/public/OHLC', params=params)
        response.raise_for_status()
        return response.json()['result'][list(response.json()['result'].keys())[0]]

    def get_all_ohlc_data(self, pair, interval, start_date, end_date):
        start = int(time.mktime(datetime.strptime(start_date, "%Y-%m-%d").timetuple()))
        end = int(time.mktime(datetime.strptime(end_date, "%Y-%m-%d").timetuple()))

        all_data = []
        since = start

        while since < end:
            data = self.fetch_ohlcv(pair, interval, since)
            if not data:
                print("No more data available.")
                break

            all_data.extend(data)
            last_timestamp = data[-1][0]

            if last_timestamp == since:
                print("No progress in fetching data. Exiting loop to avoid infinite loop.")
                break

            since = last_timestamp + 1
            time.sleep(1)

        df = pd.DataFrame(all_data, columns=['timestamp', 'open', 'high', 'low', 'close', 'vwap', 'volume', 'count'])
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='s')
        df = df[['timestamp', 'open', 'high', 'low', 'close', 'volume']].rename(columns={
            'open': 'Open', 'high': 'High', 'low': 'Low', 'close': 'Close', 'volume': 'Volume'
        })

        filepath = "ohlcv_data.csv"
        df.to_csv(filepath, index=False)
        print(f"Data saved to {filepath}")
        return df

# Example usage:
if __name__ == "__main__":
    kraken = KrakenWrapper()
    # current_price =kraken.current_price("XXBTZUSD")
    # print(kraken.add_trade("XXBTZUSD", 5,current_price ))
    
    
    
    # Fetch and save OHLC data
    print(kraken.get_all_ohlc_data("XXBTZUSD", 1, "2024-10-01", "2024-10-05"))

    # Other function calls:
    # print("Balance:", kraken.get_balance())
    # print("Trade Balance:", kraken.trade_balance())
    # print("Open Orders:", kraken.open_orders())
    # print("Closed Orders:", kraken.close_orders())
    # print("Trade History:", kraken.trade_history())
    # print("Current Price:", kraken.current_price("XXBTZUSD"))
    # Uncomment to place and cancel trades:
    # print("Add Trade:", kraken.add_trade("XXBTZUSD", "0.01", "30000"))
    # print("Cancel All Orders:", kraken.cancel_all_orders())
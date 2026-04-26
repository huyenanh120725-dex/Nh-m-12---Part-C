import csv
import os

class ArbitrageLogger:
    def __init__(self, filename="arbitrage_log.csv"):
        self.filename = filename
        if not os.path.exists(self.filename):
            with open(self.filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([
                    'timestamp_detected', 'pair', 'exchange_buy', 'price_ask', 'size_available_buy',
                    'exchange_sell', 'price_bid', 'size_available_sell', 'spread_pct_gross',
                    'fee_est_pct', 'spread_pct_net', 'notional_simulated_usdt', 
                    'profit_theoretical_usdt', 'latency_ms'
                ])

    def log_opportunity(self, data):
        with open(self.filename, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(data)

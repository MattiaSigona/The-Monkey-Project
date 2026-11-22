# -*- coding: utf-8 -*-
"""
Created on Sun Oct 25 15:26:23 2026

@author: matti
"""

# imprting methods
import pandas as pd
import numpy as np

# importing libraries
from class_data_gathering import Data_gathering


'''
    as benchmark is used a portfolio composed of:
        
        - 50% Vanguard FTSE All-World - IE00B3RWTH35
        - 30% Xtrackers Global Government Bond 5C - LU0908508731
        - 10% iShares Global Corporate Bond - IE00BFM6TB42
        - 10% Invesco Physical Gold - IE00B579F325

'''

class Benchmark_portfolio():
    
    benchmark_composition = {'VWCE.MI':0.5,
                             'XG7S.DE':0.3,
                             'CRPA.L':0.1,
                             'SGLD.MI':0.1}
    
    def __init__(self, df_invested_amounts, df_currencies):
        
        self.df_invested_amounts = df_invested_amounts
        self.df_currencies = df_currencies
        
        return
    
    def download_benchmark_data(self):
        
        tickers_list = list(self.benchmark_composition.keys())
        
        start_date = self.df_invested_amounts.index[0]
        
        end_date = self.df_invested_amounts.index[1]
        
        df_prices_bench = pd.DataFrame(index = [self.df_invested_amounts.index[0]])
        
        # calling Data gathering class to obtain converted prices
        
        df_prices_bench = Data_gathering(tickers_list).convert_ts_prices(
            self.df_currencies, start_date, end_date, benchmark_flag = 0)
            
        return df_prices_bench
    
    def find_benchmark_shares(self):
        
        df_prices_bench = self.download_benchmark_data()
        
        weights = np.array(list(self.benchmark_composition.values()))
        
        # total amounts invested in the proprietary portfolio at t0
        
        t0_invested_amount = self.df_invested_amounts['portfolio'].iloc[0]
        
        # monetary amounts invested in the benchmark corresponding to portofolio value
        
        monetary_weights = weights * t0_invested_amount
        
        # prices of one share of the benchmark at time 0 and number of shares corresponding to portfolio values
        
        t0_prices_bench = df_prices_bench.iloc[0].to_numpy()
        
        benchmark_shares = (np.round(monetary_weights / t0_prices_bench).astype(int).tolist())
        
        return benchmark_shares
    
    def benchmark_portfolio_attributes(self):
        
        benchmark_tickers = list(self.benchmark_composition.keys())
        
        benchmark_shares = self.find_benchmark_shares()
        
        return benchmark_tickers, benchmark_shares

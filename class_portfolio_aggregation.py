# -*- coding: utf-8 -*-
"""
Created on Mon Sep 21 20:59:21 2026

@author: matti
"""
# imports
import pandas as pd
from class_data_gathering import Data_gathering
from class_returns import Returns

class Portfolio_aggregation:
    
    def __init__(self, tickers, shares, start_date, end_date, df_currencies):
        
        self.tickers = tickers
        self.shares = shares
        self.start_date = start_date
        self.end_date = end_date
        self.df_currencies = df_currencies
        
        return
    
    def dates_compiler(self):
        
        # df containing converted prices
        
        df_converted_prices = Data_gathering(self.tickers).convert_ts_prices(self.df_currencies, self.start_date, self.end_date)
        
        # initializing returns df
            
        df_returns = pd.DataFrame(index = df_converted_prices.index, columns = df_converted_prices.columns)
        
        for c in df_returns.columns:
            
            df_returns[c] = Returns().simple_returns(df_converted_prices[c]) 
            
        df_returns = df_returns.dropna()
        
        return df_converted_prices, df_returns
    
    def weights_finder(self, df_converted_prices):
        
        w_col_names = self.tickers
        
        df_weights = pd.DataFrame()
        
        df_weights[w_col_names] = df_converted_prices[self.tickers].div(df_converted_prices['portfolio'], axis = 0)
        
        return df_weights
    
    def portfolio_returns(self, df_converted_prices, df_returns):
        
        # creating portfolio with invested monetary amounts for single assets and portfolio
        
        df_invested_amounts = pd.DataFrame(df_converted_prices.values * self.shares, index = df_converted_prices.index, columns = df_converted_prices.columns)
        
        df_invested_amounts['portfolio'] = df_invested_amounts.sum(axis = 1)
        
        # computing portfolio weights
        
        df_weights = self.weights_finder(df_invested_amounts.copy())
        
        # setting the dates of the weights to the dates of the returns
        
        df_weights = df_weights[df_weights.index.isin(df_returns.index)]
        
        df_ret_portfolio = df_returns.copy()
        
        df_ret_portfolio['portfolio'] = (df_ret_portfolio[self.tickers].values * df_weights.values).sum(axis = 1)
        
        return df_ret_portfolio, df_weights, df_invested_amounts
    
    def portfolio_metrics(self):
        
        df_converted_prices, df_returns = self.dates_compiler()
        
        df_ret_portfolio, df_weights, df_invested_amounts = self.portfolio_returns(df_converted_prices, df_returns)
        
        return df_converted_prices, df_returns, df_ret_portfolio, df_weights, df_invested_amounts

'''

def set_start_date(time_delta):
        
    end_date = datetime.today()
        
    start_date = end_date + relativedelta(years = - time_delta)
    
    start_date = start_date.strftime("%Y-%m-%d")
    
    end_date = end_date.strftime("%Y-%m-%d")
        
    return start_date, end_date


# setting portfolio composition
time_delta = 5
shares = [50, 30, 30]
tickers = ['AAPL', 'UCG.MI', 'HM-B.ST']
start_date, end_date = set_start_date(time_delta)
df_currencies = FX_manager().fx_series_download(start_date, end_date)

Portfolio_aggregation(tickers, shares, start_date, end_date, df_currencies).portfolio_metrics()
'''
# -*- coding: utf-8 -*-
"""
Created on Mon Sep 21 20:59:21 2026

@author: matti
"""
# imports
import pandas as pd
import numpy as np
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
    
    def shares_type_finder(self, prices_at_start_date):
        
        invested_amount_t0 = 50000
        
        if isinstance(self.shares[0], int):
            
            converted_shares = self.shares
            
        elif isinstance(self.shares[0], float):
            
            monetary_amount = invested_amount_t0 * np.array(self.shares)
            
            converted_shares = monetary_amount/prices_at_start_date.values
            
            converted_shares = np.round(converted_shares, decimals = 0).astype(int).tolist()
        
        return converted_shares
    
    def dates_compiler(self, benchmark_flag):
        
        # df containing converted prices
        
        self.data_gatherer = Data_gathering(self.tickers)
        
        df_converted_prices = self.data_gatherer.convert_ts_prices(self.df_currencies, self.start_date, self.end_date, benchmark_flag)
        
        # initializing returns df
            
        df_returns = pd.DataFrame(index = df_converted_prices.index, columns = df_converted_prices.columns)
        
        for c in df_returns.columns:
            
            df_returns[c] = Returns().simple_returns(df_converted_prices[c]) 
            
        df_returns = df_returns.dropna()
        
        return df_converted_prices, df_returns
    
    def weights_finder(self, df_converted_prices):

        # finding weights using the monetary amounts invested in the portfolio
        
        w_col_names = self.tickers
        
        df_weights = pd.DataFrame()
        
        df_weights[w_col_names] = df_converted_prices[self.tickers].div(df_converted_prices['portfolio'], axis = 0)
        
        return df_weights
    
    def portfolio_returns(self, df_converted_prices, df_returns, prices_at_start_date):
        
        # importing converted shares list
        
        converted_shares = self.shares_type_finder(prices_at_start_date)
        
        # creating portfolio with invested monetary amounts for single assets and portfolio
        
        df_invested_amounts = pd.DataFrame(df_converted_prices.values * converted_shares, index = df_converted_prices.index, columns = df_converted_prices.columns)
        
        df_invested_amounts['portfolio'] = df_invested_amounts.sum(axis = 1)
        
        # computing portfolio weights
        
        df_weights = self.weights_finder(df_invested_amounts.copy())
        
        # setting the dates of the weights to the dates of the returns
        
        df_weights = df_weights[df_weights.index.isin(df_returns.index)]
        
        df_ret_portfolio = df_returns.copy()
        
        df_ret_portfolio['portfolio'] = (df_ret_portfolio[self.tickers].values * df_weights.values).sum(axis = 1)
        
        return df_ret_portfolio, df_weights, df_invested_amounts
    
    def portfolio_metrics(self, benchmark_flag = 0):
        
        df_converted_prices, df_returns = self.dates_compiler(benchmark_flag)
        
        prices_at_start_date = df_converted_prices.iloc[0]
        
        df_ret_portfolio, df_weights, df_invested_amounts = self.portfolio_returns(df_converted_prices, df_returns, prices_at_start_date)
        
        return df_converted_prices, df_returns, df_ret_portfolio, df_weights, df_invested_amounts

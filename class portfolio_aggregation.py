# -*- coding: utf-8 -*-
"""
Created on Mon Sep 21 20:59:21 2026

@author: matti
"""
import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime
from dateutil.relativedelta import relativedelta

from data_gathering import download_ts, simple_returns

class Portfolio_aggregation:
    
    def __init__(self, tickers):
        
        self.tickers = tickers
        
        return
    
    def dates_compiler(self):
        
        dfs = {}
        
        for ticker in self.tickers:
            
            dfs[f'{ticker}'] = download_ts(ticker)
            
        df_merged = pd.DataFrame(index = dfs[list(dfs.keys())[0]].index)
        
        for key in dfs.keys():
            
            df_merged = df_merged.join(dfs[key], how = 'inner')
            
        df_ret_merged = pd.DataFrame(index = df_merged.index, columns = df_merged.columns)
        
        for c in df_ret_merged.columns:
            
            df_ret_merged[c] = simple_returns(df_merged[c])
            
        df_ret_merged = df_ret_merged.dropna()
        
        return df_merged, df_ret_merged
    
    def weights_finder(self, df_merged):
        
        df_merged['total'] = df_merged.sum(axis = 1)
        
        w_col_names = [x + '_weight' for x in self.tickers]
        
        df_merged[w_col_names] = df_merged[self.tickers].div(df_merged['total'], axis = 0)
        
        df_weights = df_merged[w_col_names]
        
        return df_weights
    
    def portfolio_returns(self, shares: list):
        
        df_merged, df_ret_merged = self.dates_compiler()
        
        df_invested_amounts = pd.DataFrame(df_merged.values * shares, index = df_merged.index, columns = df_merged.columns)
        
        df_weights = self.weights_finder(df_invested_amounts)
        
        # setting the dates of the weights to the dates of the returns
        
        df_weights = df_weights[df_weights.index.isin(df_ret_merged.index)]
        
        df_ret_portfolio = df_ret_merged.copy()
        
        df_ret_portfolio['portfolio'] = (df_ret_portfolio[self.tickers].values * df_weights.values).sum(axis = 1)
        
        return df_ret_portfolio
    
shares = [50, 30, 100]
Portfolio_aggregation(['AAPL', 'UCG.MI', 'SAP']).portfolio_returns(shares)
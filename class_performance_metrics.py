# -*- coding: utf-8 -*-
"""
Created on Wed Oct  7 19:37:28 2026

@author: matti
"""

import yfinance as yf
import pandas as pd
import numpy as np
from class_risk_metrics import Risk_metrics

class Performance_metrics:
    
    def __init__(self, df_invested_amounts, df_ret_portfolio, df_weights, time_delta, portfolio_volatility):
        
        self.df_invested_amounts = df_invested_amounts
        self.df_ret_portfolio = df_ret_portfolio
        self.df_weights = df_weights
        self.time_delta = time_delta
        self.portfolio_volatility = portfolio_volatility
        
        return
    
    def get_risk_free(self, rf_proxy = 'IS0L.DE'):
        
        # using the yield of the ETF proxy as proxy for the bund 
        
        rf_rate = yf.Ticker(rf_proxy).info.get('yield')
        
        return rf_rate
    
    def component_return(self):
        
        cols = self.df_ret_portfolio.columns[:-1]
        
        ret_tickers = self. df_ret_portfolio[cols].to_numpy()
        
        weight_tickers = self.df_weights.to_numpy()
        
        component_returns = ret_tickers * weight_tickers
        
        # creating df with historical mean component return linearized
        
        mean_component_returns = (np.mean(component_returns, axis = 0).reshape(1,-1))*252
        
        df_component_returns = pd.DataFrame(mean_component_returns, columns = cols, 
                                            index = ['Absolute component returns'])
        
        # computing mean portfolio returns linearized
        
        mean_portfolio_return = (self.df_ret_portfolio['portfolio'].mean())*252
        
        # creating final df
        
        df_component_returns['Portfolio'] = mean_portfolio_return
        
        df_component_returns.loc['Relative component returns'] = df_component_returns.iloc[0]/mean_portfolio_return
        
        return df_component_returns
    
    def cagr(self):
        
        start_value = self.df_invested_amounts.loc[self.df_invested_amounts.index[0],'portfolio']
        
        end_value = self.df_invested_amounts.loc[self.df_invested_amounts.index[-1],'portfolio']
        
        cagr = ((end_value / start_value) ** (1 / self.time_delta) - 1)
        
        return cagr
    
    def sharpe_ratio(self):
        
        cagr = self.cagr()
        
        rf_rate = self.get_risk_free()
        
        sharpe_ratio = (cagr - rf_rate) / self.portfolio_volatility
        
        return sharpe_ratio
    
    def calmar_ratio(self, mdd):
        
        cagr = self.cagr()
        
        calmar_ratio = cagr / abs(mdd)
        
        return calmar_ratio
    
    def sortino_ratio(self, df_ret_portfolio):
        
        rf_rate = self.get_risk_free()
        
        cagr = self.cagr()
        
        downside_risk = Risk_metrics(
            df_ret_portfolio, self.df_invested_amounts, self.df_weights).downside_volatility(rf_rate)
        
        sortino_ratio = (cagr - rf_rate) / downside_risk
        
        return sortino_ratio
    
    def portfolio_performance_metrics(self, df_ret_portfolio, mdd):
        
        cagr = self.cagr()
        
        sharpe_ratio = self.sharpe_ratio()
        
        df_component_returns = self.component_return()
        
        calmar_ratio = self.calmar_ratio(mdd)
        
        sortino_ratio = self.sortino_ratio(df_ret_portfolio)
        
        return cagr, sharpe_ratio, df_component_returns, calmar_ratio, sortino_ratio

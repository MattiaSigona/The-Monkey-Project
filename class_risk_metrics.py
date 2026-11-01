# -*- coding: utf-8 -*-
"""
Created on Sun Sep 13 18:27:04 2026

@author: matti
"""

import pandas as pd
import numpy as np
import statsmodels.api as sm

class Risk_metrics:
    
    def __init__(self, portfolio_returns, df_invested_amounts, df_weights):
        
        self.portfolio_returns = portfolio_returns
        self.df_invested_amounts = df_invested_amounts
        self.df_weights = df_weights
        
        return
    
    def historical_volatility(self):
        
        df = self.portfolio_returns.copy()
        
        # estimate vol of portfolio and components
        
        volatilities = pd.DataFrame(index = ['historical vol daily', 'historical vol yearly'],
                                    columns = df.columns)
        
        for c in volatilities.columns:
            
            volatilities.loc['historical vol daily', c] = df[c].std()
            
            volatilities.loc['historical vol yearly', c] = df[c].std() * np.sqrt(252)
        
        return volatilities
    
    def downside_volatility(self, target_ret = 0):
        
        df = self.portfolio_returns.copy()
        
        df_neg_ret = df[df['portfolio'] < 0]['portfolio']
        
        downside_volatility = np.sqrt(np.sum((df_neg_ret.values - target_ret)**2) / df_neg_ret.shape[0])
        
        return downside_volatility
    
    def historical_var(self, portfolio_returns, var_lvl = 0.01, weight = 0.97):
        
        df = portfolio_returns.copy()
        
        df['observation'] = list(range(len(df)-1, -1, -1))
            
        df['weights'] = ((1-weight)/(1-weight ** df.shape[0])) * weight ** df['observation']
            
        df_sorted = df.sort_values(by = 'portfolio')
            
        df_sorted['cumsum_weights'] = df_sorted['weights'].cumsum()
            
        df_sorted['check'] = (df_sorted['cumsum_weights'] > var_lvl)
            
        # var calcolato come media tra gli scenari al primo percentile
            
        true_index = df_sorted[df_sorted['check'] == True].index[0]
            
        try:
            
            false_index = df_sorted[df_sorted['check'] == False].index[-1]
                
        except:
                
            false_index = df_sorted[df_sorted['check'] == True].index[0]
            
        var = (df_sorted.loc[true_index, 'portfolio'] + df_sorted.loc[false_index, 'portfolio']) / 2
        
        return var, df_sorted
    
    def historical_cvar(self, df_sorted):
        
        tail_obs = df_sorted[df_sorted['check'] == False]
        
        cvar = tail_obs['portfolio'].mean()
        
        return cvar
    
    def local_component_var(self, var, df_sorted, weights):
        
        # finding indexes to compute VaR
        
        true_index = df_sorted[df_sorted['check'] == True].index[0]
            
        try:
            
            false_index = df_sorted[df_sorted['check'] == False].index[-1]
                
        except:
                
            false_index = df_sorted[df_sorted['check'] == True].index[0]
            
        # computing returns at VaR dates
        
        assets_name = list(self.portfolio_returns.columns[:-1])
        
        true_idx_ret = (weights.loc[true_index].values * df_sorted[assets_name].loc[true_index].values)
        
        false_idx_ret = (weights.loc[false_index].values * df_sorted[assets_name].loc[false_index].values)
        
        component_var = (true_idx_ret + false_idx_ret) / 2
        
        # creating df with component VaR
        
        df_component_var = pd.DataFrame([component_var], columns = assets_name, 
                                        index = ['Absolute component VaR'])
        
        df_component_var['Portfolio VaR'] = var
        
        df_component_var.loc['Relative component VaR'] = df_component_var.iloc[0]/var
        
        return df_component_var
    
    def garman_component_var(self, var):
        
        df_portfolio_returns = self.portfolio_returns.copy()
        
        tickers = list(df_portfolio_returns.columns[:-1])
        
        # creating df for regression results
        
        df_regression = pd.DataFrame(columns = tickers, index = ['Beta', 'R squared adj'])
        
        # setting X variable for linear regression
        
        X = df_portfolio_returns['portfolio']
        
        # setting loop to perform regression on each component
        
        for ticker in tickers:
            
            y = df_portfolio_returns[ticker] * self.df_weights[ticker]
            
            model = sm.OLS(y, X)
            
            results = model.fit()
            
            beta = results.params['portfolio']
            
            r_squared = results.rsquared_adj
            
            # filling dataframe
            
            df_regression.loc['Beta', ticker] = beta
            
            df_regression.loc['R squared adj', ticker] = r_squared
            
        # calculating garman component var
        
        df_garman_comp_var = pd.DataFrame(columns = tickers, index = ['Absolute component VaR'])
        
        for ticker in df_regression.columns:
            
            df_garman_comp_var.loc['Absolute component VaR', ticker] = df_regression.loc['Beta', ticker] * var
            
        # adding var value and component var relative
        
        df_garman_comp_var['Portfolio VaR'] = var
        
        df_garman_comp_var.loc['Relative component VaR'] = df_garman_comp_var.iloc[0]/var
        
        return df_regression, df_garman_comp_var
    
    def drawdown(self, df_invested_returns):
        
        df_dd = df_invested_returns['portfolio'].copy().to_frame()
        
        df_dd['maximum'] = df_dd['portfolio'].cummax()
        
        df_dd['drawdown'] = (df_dd['portfolio'] - df_dd['maximum']) / df_dd['maximum']
        
        mdd = df_dd['drawdown'].min()
        
        return df_dd, mdd
    
    def portfolio_risk_metrics(self):
        
        volatilities = self.historical_volatility()
        
        var, df_sorted = self.historical_var(self.portfolio_returns)
        
        cvar = self.historical_cvar(df_sorted)
        
        df_component_var = self.local_component_var(var, df_sorted, self.df_weights)
        
        _, df_garman_comp_var = self.garman_component_var(var)
        
        df_dd, mdd = self.drawdown(self.df_invested_amounts)
        
        return volatilities, var, cvar, df_component_var, df_garman_comp_var, df_dd, mdd
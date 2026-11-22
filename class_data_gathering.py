# -*- coding: utf-8 -*-
"""
Created on Thu Feb 13 20:28:14 2025

@author: matti
"""

import pandas as pd
import yfinance as yf
from class_fx_manager import FX_manager

class Data_gathering:

    def __init__(self, tickers_list):
        
        self.tickers_list = tickers_list
        
        return

    def get_tickers_info(self):
        
        tickers_obj = yf.Tickers(self.tickers_list)
        
        currencies_dict = {}
        
        df_info = pd.DataFrame(index = ['Country', 'Industry'], columns = self.tickers_list)

        for ticker in self.tickers_list:
           
            info = tickers_obj.tickers[ticker].info
            
            currencies_dict[ticker] = info.get("currency", "USD")  # default to usd if missing
            
            df_info.loc['Country', ticker] = info.get('country')
            
            df_info.loc['Industry', ticker] = info.get('industry')
            
        df_info = df_info.fillna('Fund')
        
        self.df_info = df_info

        return currencies_dict, df_info

    def download_all_ts(self, start_date, end_date):
    
        df = yf.download(tickers = self.tickers_list, start = start_date, 
                         end = end_date, interval = "1d",)

        # managing multiIndex
        
        prices_df = df["Close"][self.tickers_list].copy()
        
        return prices_df

    def convert_ts_prices(self, df_currencies, start_date, end_date, benchmark_flag):
        
        # massive download
        
        prices_df = self.download_all_ts(start_date, end_date)
        
        # if benchmark_flag = 1 the nan in prices_df are filled
        
        if benchmark_flag == 1:
            
            prices_df = prices_df.ffill()
        
        # dropping days with nan
        
        prices_df = prices_df.dropna()
        
        currencies_dict,_ = self.get_tickers_info()

        final_df = pd.DataFrame(index = prices_df.index)

        # converting currencies
        
        for ticker in self.tickers_list:
            
            currency = currencies_dict[ticker]
            
            prices = prices_df[ticker]

            df_currency_adj = FX_manager().set_fx_dataframe(df_currencies, currency, start_date, end_date)
            
            colname_curr = f"{currency}EUR"

            fx_rates = df_currency_adj[colname_curr]

            # index-matched multiplication
            
            final_df[ticker] = prices * fx_rates

        return final_df

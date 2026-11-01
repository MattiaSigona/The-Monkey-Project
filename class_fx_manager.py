# -*- coding: utf-8 -*-
"""
Created on Wed Oct  7 14:15:08 2026

@author: matti
"""

import yfinance as yf

class FX_manager:

    def __init__(self):
       
        self.default_currencies = ["USD", "GBP", "JPY"]
        
        return

    def fx_series_download(self, start_date, end_date):
        
        # defining ticker list
        
        tickers_list = [f"{cur}EUR=X" for cur in self.default_currencies]

        # downloading data
        
        data = yf.download(
            tickers = tickers_list, start = start_date, end = end_date, interval = "1d")

        # managing multiIndex
        
        df_currencies = data["Close"][tickers_list].copy()

        # renaming columns
        
        df_currencies.columns = [c.split("=")[0] for c in df_currencies.columns]

        # adding a eureur exchange rate fixed to 1
        
        df_currencies["EUREUR"] = 1.0

        # filling nan
        
        df_currencies = df_currencies.ffill().bfill()

        return df_currencies

    def get_new_fx(self, currency, df_currencies, start_date, end_date):
    
        if currency == "EUR":
            
            if "EUREUR" not in df_currencies.columns:
                
                df_currencies["EUREUR"] = 1.0
                
            return df_currencies

        ticker_currency = f"{currency}EUR=X"
        
        colname = f"{currency}EUR"

        # downloading missing fx rate
        
        new_data = yf.download(tickers = ticker_currency, start = start_date, end = end_date, interval = "1d",)

        # checking if df is empty

        if not new_data.empty:

            df_currencies[colname] = new_data["Close"]
            
            df_currencies[colname] = df_currencies[colname].ffill()

        return df_currencies

    def set_fx_dataframe(self, df_currencies, currency, start_date, end_date):
        
        colname_curr = currency + "EUR"

        if colname_curr not in df_currencies.columns:
            
            df_currencies = self.get_new_fx(currency, df_currencies, start_date, end_date)

        return df_currencies
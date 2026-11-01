# -*- coding: utf-8 -*-
"""
Created on Sat Jul 27 10:48:28 2024

@author: matti
"""

import pandas as pd

class Returns:
    
    def __init__(self):
        
        pass
    
    def simple_returns(self, prices):
        
        prices_vect = prices.to_numpy()
        
        # computing simple returns
        
        returns = (prices_vect[1:]/prices_vect[:-1]) - 1
        
        df_returns = pd.DataFrame(returns, index = prices.index[1:], columns = [prices.name])
        
        return df_returns
    

    
    
    
        


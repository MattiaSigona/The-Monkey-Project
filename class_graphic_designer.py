# -*- coding: utf-8 -*-
"""
Created on Sun Oct 18 11:32:06 2026

@author: matti
"""

# importing libraries
import pandas as pd
import plotly.express as px
import plotly.io as pio

# setting plots parameters
pio.renderers.default = 'png'


class Graphic_designer:
    
    def __init__(self):
        # Mappatura discreta dei colori per garantire che il benchmark sia sempre fucsia
        # Il colore del portafoglio principale (Monkeyfolio) viene impostato su un blu scuro elegante corporativo
        self.color_map = {
            'Monkeyfolio': '#1F77B4', # navy blue colour
            'Monkey Benchmark': '#FF00FF'  # magenta colour
        }
        return
    
    def scatter_plot(self, df, plot_title, y_label):
        """
        Crea uno scatter plot. 
        df deve contenere una colonna 'Monkeyfolio' e una colonna 'Monkey Benchmark'
        """
        fig = px.scatter(
            df,
            x = df.index,
            y = df.columns,
            title = plot_title,
            labels = {'x': 'Date', 'value': y_label, 'variable': 'Strategy'},
            color_discrete_map = self.color_map
        )
        return fig
    
    def line_plot(self, df, plot_title, y_label):
        """
        Crea un grafico a linee. 
        df deve contenere una colonna 'Monkeyfolio' e una colonna 'Monkey Benchmark'
        """
        fig = px.line(
            df,
            x = df.index,
            y = df.columns,
            title = plot_title,
            labels = {'x': 'Date', 'value': y_label, 'variable': 'Strategy'},
            color_discrete_map = self.color_map
        )
        return fig
    
    def pie_plot(self, df, plot_title):
        """
        Mostra l'asset allocation dell'ultimo giorno disponibile (solo portafoglio attivo)
        """
        df_percentage_last = df.iloc[-1].copy()
        df_percentage_last = df_percentage_last.reset_index()
        df_percentage_last.columns = ['Composition', 'Weights']
        
        fig = px.pie(
            df_percentage_last,
            names = 'Composition',
            values = 'Weights',
            title = plot_title
        )
        return fig
    
    def correlation_heatmap(self, df, plot_title):
        """
        Genera la heatmap delle correlazioni dei titoli
        """
        corr_matrix = df.corr()
        
        colour_scale = [[0, '#FFFDD0'], [1, '#FF00FF']] # colours for heatmap
        
        fig = px.imshow(
            corr_matrix,
            text_auto = '.2f',          
            color_continuous_scale = colour_scale, 
            zmin = -1, zmax = 1,          
            title = plot_title
        )
        return fig
    
    def layout_updater(self, fig):
        # 1. Configurazione globale pulita
        fig.update_layout(
            title_x = 0.5, 
            font = dict(size = 16, color = 'black', family = 'Times New Roman'),
            title_font = dict(size = 24),
            plot_bgcolor = 'white',                                      
            paper_bgcolor = '#F5F5F5'
        )
        
        # 2. Controllo del tipo di grafico per l'adeguamento del layout specifico
        if fig.data[0].type == 'heatmap':
            # squaring shape of plot
            fig.update_layout(
                yaxis = dict(scaleanchor = "x", scaleratio = 1),
                coloraxis_colorbar = dict(title = "Correlation") 
            )
        elif fig.data[0].type == 'pie':
            fig.update_traces(textinfo = 'percent')
        else:
            # Layout unificato per grafici di serie storiche (linee e scatter)
            fig.update_layout(hovermode = 'x unified')
            
            # Gestione sicura delle date per l'asse X
            x_data = pd.to_datetime(fig.data[0].x)
            data_min = x_data.min()
            data_max = x_data.max()
            
            fig.update_xaxes(
                type = 'date',
                tickformat = '%Y-%m',
                range = [data_min, data_max]
            )
        
        # Ritorniamo il grafico mostrandolo a schermo senza interrompere l'output
        fig.show()
        return fig
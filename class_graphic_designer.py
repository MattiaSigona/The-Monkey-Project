# -*- coding: utf-8 -*-
"""
Created on Sun Oct 18 11:32:06 2026

@author: matti
"""

# importing libraries
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio

# setting plots parameters
pio.renderers.default = 'png'


class Graphic_designer:
    
    def __init__(self):
        # discrete colour map: the benchmark is always magenta,
        # the main portfolio (Monkeyfolio) is a corporate navy blue
        self.color_map = {
            'Monkeyfolio': '#1F77B4', # navy blue colour
            'Monkey Benchmark': '#FF00FF'  # magenta colour
        }
        return
    
    def scatter_plot(self, df, plot_title, y_label):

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
    
    def sunburst_plot(self, df, plot_title):

        fig = px.sunburst(
            df,
            path = ['Country', 'Industry'],
            values = 'Amounts',
            color = 'Industry',
            title = plot_title
        )
        
        fig.update_traces(
            textinfo = 'label+percent root',
            insidetextorientation = 'radial'
        )
        
        return fig
    
    def correlation_heatmap(self, df, plot_title):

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
        # 1. clean global configuration
        fig.update_layout(
            title_x = 0.5, 
            font = dict(size = 16, color = 'black', family = 'Times New Roman'),
            title_font = dict(size = 24),
            plot_bgcolor = 'white',                                     
            paper_bgcolor = '#F5F5F5'
        )
        
        # 2. unified legend for all chart types: vertical, right side
        fig.update_layout(legend = dict(orientation = 'v'))
        
        # 3. chart-specific layout adjustments
        if fig.data[0].type == 'heatmap':
            # squaring shape of plot
            fig.update_layout(
                yaxis = dict(scaleanchor = "x", scaleratio = 1),
                coloraxis_colorbar = dict(title = "Correlation") 
            )
        elif fig.data[0].type == 'pie':
            fig.update_traces(textinfo = 'percent')
        elif fig.data[0].type == 'sunburst':
            # colours and text are already set in sunburst_plot
            pass
        else:
            # unified layout for time series charts (lines and scatter)
            fig.update_layout(hovermode = 'x unified')
            
            # safe date handling for the X axis
            x_data = pd.to_datetime(fig.data[0].x)
            data_min = x_data.min()
            data_max = x_data.max()
            
            fig.update_xaxes(
                type = 'date',
                tickformat = '%Y-%m',
                range = [data_min, data_max]
            )
            
        # showing the chart without interrupting the output
        fig.show()
        
        return fig

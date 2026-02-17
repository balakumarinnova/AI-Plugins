"""
Forecast visualization module using Plotly
Generates interactive charts for demand forecasting
"""
import plotly.graph_objects as go
from typing import Dict, Optional


class ForecastVisualizer:
    """Creates interactive forecast visualizations using Plotly"""
    
    # Modern Color Palette
    COLORS = {
        'background': '#111827',      # Very dark blue/gray
        'paper': '#1f2937',           # Slightly lighter
        'text': '#f3f4f6',            # White/Gray
        'grid': 'rgba(255, 255, 255, 0.1)',
        'actual': '#818cf8',          # Indigo
        'forecast_7': '#34d399',      # Emerald
        'forecast_30': '#22d3ee',     # Cyan
        'ci_fill': 'rgba(52, 211, 153, 0.1)',  # Greenish transparent
        'ci_line': 'rgba(52, 211, 153, 0.0)'   # Invisible bounding line
    }
    
    def __init__(self, config=None):
        """Initialize visualizer with optional config"""
        self.config = config
    
    def create_forecast_chart(self, data: Dict, title: str = "Demand Forecast Analysis") -> str:
        """
        Create an interactive forecast chart
        
        Args:
            data: Dictionary containing:
                - timestamps: List of timestamp strings
                - actual: List of actual consumption values
                - forecast_7day: List of 7-day forecast values
                - forecast_30day: List of 30-day forecast values
                - lower_bound: (Optional) Lower confidence bound
                - upper_bound: (Optional) Upper confidence bound
            title: Chart title
            
        Returns:
            HTML string containing the interactive chart
        """
        fig = go.Figure()
        
        timestamps = data.get('timestamps', [])
        
        # --- 1. Confidence Intervals (Background) ---
        if 'lower_bound' in data and 'upper_bound' in data:
            lower_bound = data['lower_bound']
            upper_bound = data['upper_bound']
            
            if lower_bound and upper_bound:
                # Create filled area for confidence interval
                fig.add_trace(go.Scatter(
                    x=timestamps + timestamps[::-1],
                    y=upper_bound + lower_bound[::-1],
                    fill='toself',
                    fillcolor=self.COLORS['ci_fill'],
                    line=dict(color=self.COLORS['ci_line']),
                    hoverinfo="skip",
                    showlegend=True,
                    name='Confidence Range'
                ))
        
        # --- 2. Actual Consumption (Historical) ---
        if 'actual' in data and data['actual']:
            fig.add_trace(go.Scatter(
                x=timestamps,
                y=data['actual'],
                mode='lines',
                name='Actual Consumption',
                line=dict(color=self.COLORS['actual'], width=2),
                hovertemplate='%{y:.2f} units<extra>Actual</extra>'
            ))
        
        # --- 3. 7-Day Forecast ---
        if 'forecast_7day' in data and data['forecast_7day']:
            fig.add_trace(go.Scatter(
                x=timestamps,
                y=data['forecast_7day'],
                mode='lines',
                name='7-Day Forecast',
                line=dict(color=self.COLORS['forecast_7'], width=2, dash='solid'),
                hovertemplate='%{y:.2f} units<extra>7-Day Forecast</extra>'
            ))
        
        # --- 4. 30-Day Forecast ---
        if 'forecast_30day' in data and data['forecast_30day']:
            fig.add_trace(go.Scatter(
                x=timestamps,
                y=data['forecast_30day'],
                mode='lines',
                name='30-Day Forecast',
                line=dict(color=self.COLORS['forecast_30'], width=2, dash='dot'),
                hovertemplate='%{y:.2f} units<extra>30-Day Forecast</extra>'
            ))
        
        # --- 5. Layout & Styling ---
        fig.update_layout(
            title=dict(
                text=f'<b>{title}</b>',
                font=dict(size=24, color=self.COLORS['text'], family="Arial, sans-serif"),
                x=0.01, y=0.95
            ),
            paper_bgcolor=self.COLORS['background'],
            plot_bgcolor=self.COLORS['background'],
            font=dict(color=self.COLORS['text']),
            
            # Legend styling
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1,
                bgcolor='rgba(0,0,0,0)',
                font=dict(size=12)
            ),
            
            # Axes styling
            xaxis=dict(
                showgrid=True,
                gridcolor=self.COLORS['grid'],
                zeroline=False,
                showline=True,
                linecolor=self.COLORS['grid']
            ),
            yaxis=dict(
                showgrid=True,
                gridcolor=self.COLORS['grid'],
                zeroline=False,
                title='Units',
                showline=True,
                linecolor=self.COLORS['grid']
            ),
            
            hovermode="x unified",
            margin=dict(l=40, r=40, t=80, b=40),
            height=600,
        )
        
        # Range Slider (Bottom)
        fig.update_xaxes(
            rangeslider_visible=True,
            rangeselector=dict(
                buttons=list([
                    dict(count=1, label="1m", step="month", stepmode="backward"),
                    dict(count=6, label="6m", step="month", stepmode="backward"),
                    dict(count=1, label="YTD", step="year", stepmode="todate"),
                    dict(count=1, label="1y", step="year", stepmode="backward"),
                    dict(step="all", label="All")
                ]),
                bgcolor=self.COLORS['paper'],
                activecolor='gray',
                font=dict(color='white')
            )
        )
        
        # Convert to HTML
        html_string = fig.to_html(include_plotlyjs='cdn', full_html=True)
        return html_string

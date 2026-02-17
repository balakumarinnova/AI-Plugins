"""
Standalone script to generate a modern, interactive forecast graph.
Reads 'train_data.csv' and outputs 'forecast_graph.html'.
"""
import pandas as pd
import plotly.graph_objects as go
import numpy as np
import os

# --- Configuration ---
DATA_FILE = 'train_data.csv'
OUTPUT_FILE = 'forecast_graph.html'

# Modern Color Palette
COLORS = {
    'background': '#111827',      # Very dark blue/gray
    'paper': '#1f2937',           # Slightly lighter
    'text': '#f3f4f6',            # White/Gray
    'grid': 'rgba(255, 255, 255, 0.1)',
    'actual': '#818cf8',          # Indigo
    'forecast_7': '#34d399',      # Emerald
    'forecast_30': '#22d3ee',     # Cyan
    'ci_fill': 'rgba(52, 211, 153, 0.1)', # Greenish transparent
    'ci_line': 'rgba(52, 211, 153, 0.0)'  # Invisible bounding line
}

def load_and_process_data(file_path):
    """Loads and preprocesses the CSV data, aggregating by date for a clear signal."""
    print(f"Loading data from {file_path}...")
    try:
        df = pd.read_csv(file_path)
        
        # Ensure timestamp is datetime
        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
        else:
            print("Warning: No 'timestamp' column found. Creating synthetic dates.")
            df['timestamp'] = pd.date_range(start='2023-01-01', periods=len(df), freq='D')

        # --- AGGREGATION STEP ---
        # Group by date to show TOTAL demand across all parts (fixes the "periodic/sawtooth" look)
        # We use sum() for consumption to show total volume
        # We use means for stock levels to get an average safety stock level
        agg_dict = {
            'Expected Consumption': 'sum',
            'Forecast 7-Day': 'sum',
            'Forecast 30-Day': 'sum',
        }
        
        # Add Min/Max stock if they exist
        if 'Min Stock' in df.columns: agg_dict['Min Stock'] = 'sum'
        if 'Max Stock' in df.columns: agg_dict['Max Stock'] = 'sum'
            
        df_agg = df.groupby('timestamp').agg(agg_dict).reset_index()
        df_agg = df_agg.sort_values('timestamp')

        return df_agg
    except FileNotFoundError:
        print(f"Error: File {file_path} not found.")
        return None
    except Exception as e:
        print(f"Error loading data: {e}")
        return None

def create_interactive_graph(df):
    """Generates the Plotly figure."""
    print("Generating graph...")
    
    fig = go.Figure()

    # --- 1. Confidence Intervals (Background) ---
    # We'll use Min/Max Stock or simple statistical bounds if columns exist
    lower_col = 'Min Stock' if 'Min Stock' in df.columns else None
    upper_col = 'Max Stock' if 'Max Stock' in df.columns else None
    
    if lower_col and upper_col:
        # Create a filled area for interactions
        fig.add_trace(go.Scatter(
            x=pd.concat([df['timestamp'], df['timestamp'][::-1]]),
            y=pd.concat([df[upper_col], df[lower_col][::-1]]),
            fill='toself',
            fillcolor=COLORS['ci_fill'],
            line=dict(color=COLORS['ci_line']),
            hoverinfo="skip",
            showlegend=True,
            name='Confidence Range (Min/Max)'
        ))

    # --- 2. Actual Consumption (Historical) ---
    if 'Expected Consumption' in df.columns:
        fig.add_trace(go.Scatter(
            x=df['timestamp'],
            y=df['Expected Consumption'],
            mode='lines',
            name='Actual Consumption',
            line=dict(color=COLORS['actual'], width=2),
            hovertemplate='%{y:.2f} units<extra>Actual</extra>'
        ))

    # --- 3. Forecasts (Lines) ---
    if 'Forecast 7-Day' in df.columns:
        fig.add_trace(go.Scatter(
            x=df['timestamp'],
            y=df['Forecast 7-Day'],
            mode='lines',
            name='7-Day Forecast',
            line=dict(color=COLORS['forecast_7'], width=2, dash='solid'),
            hovertemplate='%{y:.2f} units<extra>7-Day Forecast</extra>'
        ))

    if 'Forecast 30-Day' in df.columns:
        fig.add_trace(go.Scatter(
            x=df['timestamp'],
            y=df['Forecast 30-Day'],
            mode='lines', # Dotted line for longer forecast
            name='30-Day Forecast',
            line=dict(color=COLORS['forecast_30'], width=2, dash='dot'),
            hovertemplate='%{y:.2f} units<extra>30-Day Forecast</extra>'
        ))

    # --- 4. Layout & Styling (The "Modern" Look) ---
    fig.update_layout(
        title=dict(
            text='<b>Demand Forecast Analysis</b>',
            font=dict(size=24, color=COLORS['text'], family="Arial, sans-serif"),
            x=0.01, y=0.95
        ),
        paper_bgcolor=COLORS['background'],
        plot_bgcolor=COLORS['background'],
        font=dict(color=COLORS['text']),
        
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
            gridcolor=COLORS['grid'],
            zeroline=False,
            showline=True,
            linecolor=COLORS['grid']
        ),
        yaxis=dict(
            showgrid=True, 
            gridcolor=COLORS['grid'], 
            zeroline=False,
            title='Units',
            showline=True,
            linecolor=COLORS['grid']
        ),
        
        hovermode="x unified", # Tooltip shows all values for that x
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
            bgcolor=COLORS['paper'],
            activecolor='gray',
            font=dict(color='white')
        )
    )

    return fig

if __name__ == "__main__":
    # 1. Load Data
    df = load_and_process_data(DATA_FILE)
    
    if df is not None:
        # 2. Filter for a single part if needed (Optional: for cleaner demo)
        # Uncomment below to filter for just one interesting part
        # if 'Part Number (OEM)' in df.columns:
        #     unique_parts = df['Part Number (OEM)'].unique()
        #     target_part = unique_parts[0] 
        #     print(f"Filtering for part: {target_part}")
        #     df = df[df['Part Number (OEM)'] == target_part]

        # 3. Create Graph
        fig = create_interactive_graph(df)
        
        # 4. Save to HTML
        print(f"Saving interactive graph to {OUTPUT_FILE}...")
        fig.write_html(OUTPUT_FILE, include_plotlyjs='cdn', full_html=True)
        print("Done! Open 'forecast_graph.html' in your browser.")
    else:
        print("Failed to generate graph.")

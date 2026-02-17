"""
Configuration settings for the Forecast Visualization Plugin
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Base directory of the forecast_graph service
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

class Config:
    """Application configuration"""
    
    # Flask settings
    DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 5003))
    
    # Data settings
    DATA_FILE = os.getenv('DATA_FILE', os.path.join(BASE_DIR, 'train_data.csv'))
    MAX_ROWS = int(os.getenv('MAX_ROWS', 10000))  # Limit for performance
    
    # Chart settings
    CHART_THEME = os.getenv('CHART_THEME', 'plotly_dark')  # or 'plotly', 'plotly_white'
    CHART_HEIGHT = int(os.getenv('CHART_HEIGHT', 600))
    
    # Color scheme (modern, vibrant colors)
    COLORS = {
        'primary': '#6366f1',      # Indigo
        'secondary': '#8b5cf6',    # Purple
        'accent': '#ec4899',       # Pink
        'success': '#10b981',      # Green
        'warning': '#f59e0b',      # Amber
        'forecast': '#3b82f6',     # Blue
        'upper_bound': '#10b981',  # Green
        'lower_bound': '#ef4444',  # Red
        'actual': '#6366f1',       # Indigo
    }
    
    # API settings
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', '*')

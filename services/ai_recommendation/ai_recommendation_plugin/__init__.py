"""
AI Recommendation Plugin for Airline Inventory Management

This plugin provides AI-powered recommendations for inventory anomalies
using LLM analysis of available data across multiple inventory tables.

NEW: Production-ready plugin interface with JSON input/output

Usage (New - Recommended for Production):
    from ai_recommendation_plugin import RecommendationPlugin
    
    # Initialize plugin
    plugin = RecommendationPlugin()
    
    # Get recommendations from JSON input
    recommendations = plugin.get_recommendations(input_data=json_dict)
    
    # Or from file
    recommendations = plugin.get_recommendations(input_file="input.json")

Usage (Legacy - For backward compatibility):
    from ai_recommendation_plugin import RecommendationEngine
    
    engine = RecommendationEngine(config)
    recommendations = engine.get_recommendations(anomaly_id="ANO-2401")
"""

__version__ = "2.0.0"
__author__ = "AI Recommendation Team"

from .plugin import RecommendationPlugin, get_recommendations
from .services.recommendation_engine import RecommendationEngine
from .config import Config
from .routes import create_blueprint

__all__ = [
    'RecommendationPlugin',
    'get_recommendations',
    'RecommendationEngine',
    'Config',
    'create_blueprint'
]

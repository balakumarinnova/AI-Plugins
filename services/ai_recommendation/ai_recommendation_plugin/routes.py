"""
API Routes for AI Recommendation Plugin

Provides Flask blueprint for REST API endpoints
"""

from flask import Blueprint, jsonify, request, current_app
import logging
from .services.recommendation_engine import RecommendationEngine
from .config import Config

logger = logging.getLogger(__name__)


def create_blueprint(config: Config = None, engine: RecommendationEngine = None) -> Blueprint:
    """
    Create Flask blueprint for AI recommendations
    
    Args:
        config: Optional configuration object
        engine: Optional recommendation engine instance
        
    Returns:
        Flask Blueprint
    """
    bp = Blueprint('ai_recommendations', __name__)
    
    # Store config and engine in blueprint
    bp.config = config
    bp.engine = engine
    
    @bp.before_request
    def initialize_engine():
        """Initialize engine if not already done"""
        if bp.engine is None:
            if bp.config is None:
                # Try to get config from app config
                bp.config = current_app.config.get('AI_RECOMMENDATION_CONFIG')
                if bp.config is None:
                    # Use default config from environment
                    bp.config = Config.from_env()
            
            bp.engine = RecommendationEngine(bp.config)
    
    @bp.route('/health', methods=['GET'])
    def health_check():
        """Health check endpoint"""
        return jsonify({
            'status': 'healthy',
            'service': 'ai-recommendation-plugin',
            'version': '1.0.0'
        })
    
    @bp.route('/anomaly/<anomaly_id>/recommendations', methods=['GET'])
    def get_recommendations(anomaly_id: str):
        """
        Get recommendations for an anomaly
        
        Args:
            anomaly_id: Anomaly ID from URL path
            
        Query Parameters:
            use_cache: Whether to use cached results (default: true)
            
        Returns:
            JSON response with recommendations
        """
        try:
            # Get query parameters
            use_cache = request.args.get('use_cache', 'true').lower() == 'true'
            
            # Generate recommendations
            logger.info(f"API request for recommendations: {anomaly_id}")
            recommendations = bp.engine.get_recommendations(anomaly_id, use_cache=use_cache)
            
            return jsonify(recommendations), 200
            
        except ValueError as e:
            logger.error(f"Validation error: {str(e)}")
            return jsonify({
                'error': 'Validation error',
                'message': str(e)
            }), 400
            
        except Exception as e:
            logger.error(f"Internal error: {str(e)}")
            return jsonify({
                'error': 'Internal server error',
                'message': 'Failed to generate recommendations'
            }), 500
    
    @bp.route('/cache/clear', methods=['POST'])
    def clear_cache():
        """
        Clear cache
        
        Request Body (JSON):
            anomaly_id: Optional anomaly ID to clear, or omit to clear all
            
        Returns:
            JSON response with status
        """
        try:
            data = request.get_json() or {}
            anomaly_id = data.get('anomaly_id')
            
            bp.engine.clear_cache(anomaly_id)
            
            return jsonify({
                'status': 'success',
                'message': f"Cache cleared for {anomaly_id}" if anomaly_id else "All cache cleared"
            }), 200
            
        except Exception as e:
            logger.error(f"Error clearing cache: {str(e)}")
            return jsonify({
                'error': 'Internal server error',
                'message': 'Failed to clear cache'
            }), 500
    
    @bp.route('/cache/stats', methods=['GET'])
    def cache_stats():
        """
        Get cache statistics
        
        Returns:
            JSON response with cache stats
        """
        try:
            stats = bp.engine.get_cache_stats()
            return jsonify(stats), 200
            
        except Exception as e:
            logger.error(f"Error getting cache stats: {str(e)}")
            return jsonify({
                'error': 'Internal server error',
                'message': 'Failed to get cache stats'
            }), 500
    
    @bp.route('/config', methods=['GET'])
    def get_config():
        """
        Get current configuration (sanitized)
        
        Returns:
            JSON response with configuration (without sensitive data)
        """
        try:
            config_dict = bp.config.to_dict()
            
            # Remove sensitive data
            if 'llm' in config_dict:
                config_dict['llm']['api_key'] = '***REDACTED***'
            if 'database' in config_dict:
                config_dict['database']['connection_string'] = '***REDACTED***'
            
            return jsonify(config_dict), 200
            
        except Exception as e:
            logger.error(f"Error getting config: {str(e)}")
            return jsonify({
                'error': 'Internal server error',
                'message': 'Failed to get configuration'
            }), 500
    
    return bp


# For backward compatibility and direct usage
def register_routes(app, config: Config = None, url_prefix: str = '/ai-recommendations'):
    """
    Register routes directly to a Flask app
    
    Args:
        app: Flask application
        config: Optional configuration object
        url_prefix: URL prefix for all routes
    """
    bp = create_blueprint(config)
    app.register_blueprint(bp, url_prefix=url_prefix)
    logger.info(f"AI Recommendation routes registered at {url_prefix}")

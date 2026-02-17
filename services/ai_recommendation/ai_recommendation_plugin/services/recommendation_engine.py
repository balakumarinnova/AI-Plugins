"""
Recommendation Engine - Main Orchestrator

This is the core service that coordinates all components to generate recommendations
"""

import logging
from typing import Dict, Any, Optional
from datetime import datetime
from ..config import Config
from ..models import Recommendation
from .data_service import DataService
from .llm_service import LLMService

logger = logging.getLogger(__name__)


class RecommendationEngine:
    """
    Main recommendation engine that orchestrates the entire process
    """
    
    def __init__(self, config: Config, data_service: Optional[DataService] = None, llm_service: Optional[LLMService] = None):
        """
        Initialize recommendation engine
        
        Args:
            config: Configuration object
            data_service: Optional data service instance (for dependency injection)
            llm_service: Optional LLM service instance (for dependency injection)
        """
        self.config = config
        self.data_service = data_service or DataService()
        self.llm_service = llm_service or LLMService(config)
        self.cache = {} if config.enable_caching else None
        
        logger.info("Recommendation engine initialized")
    
    def get_recommendations(self, anomaly_id: str, use_cache: bool = True) -> Dict[str, Any]:
        """
        Get recommendations for an anomaly
        
        Args:
            anomaly_id: Anomaly ID
            use_cache: Whether to use cached results if available
            
        Returns:
            Recommendation dictionary
        """
        # Check cache
        if use_cache and self.cache is not None and anomaly_id in self.cache:
            logger.info(f"Returning cached recommendations for {anomaly_id}")
            return self.cache[anomaly_id]
        
        try:
            # Step 1: Fetch all related data
            logger.info(f"Fetching data for anomaly {anomaly_id}")
            context = self.data_service.get_all_related_data(anomaly_id)
            
            # Step 2: Generate recommendations using LLM
            logger.info(f"Generating recommendations for anomaly {anomaly_id}")
            recommendations = self.llm_service.generate_recommendations(context)
            
            # Step 3: Add metadata
            recommendations['anomaly_id'] = anomaly_id
            recommendations['generated_at'] = datetime.utcnow().isoformat()
            
            # Step 4: Post-process recommendations (optional enhancements)
            recommendations = self._post_process_recommendations(recommendations, context)
            
            # Cache the result
            if self.cache is not None:
                self.cache[anomaly_id] = recommendations
                logger.info(f"Cached recommendations for {anomaly_id}")
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Failed to generate recommendations for {anomaly_id}: {str(e)}")
            raise
    
    def _post_process_recommendations(self, recommendations: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Post-process recommendations to add additional insights or validations
        
        Args:
            recommendations: Raw recommendations from LLM
            context: Original context data
            
        Returns:
            Enhanced recommendations
        """
        # You can add additional processing here, such as:
        # - Validate cost calculations
        # - Add additional metadata
        # - Enrich with real-time data
        # - Apply business rules
        
        # For now, just return as-is
        return recommendations
    
    def clear_cache(self, anomaly_id: Optional[str] = None):
        """
        Clear cache for specific anomaly or all
        
        Args:
            anomaly_id: Optional anomaly ID to clear, or None to clear all
        """
        if self.cache is None:
            return
        
        if anomaly_id:
            if anomaly_id in self.cache:
                del self.cache[anomaly_id]
                logger.info(f"Cleared cache for {anomaly_id}")
        else:
            self.cache.clear()
            logger.info("Cleared all cache")
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics
        
        Returns:
            Dictionary with cache stats
        """
        if self.cache is None:
            return {'enabled': False}
        
        return {
            'enabled': True,
            'size': len(self.cache),
            'anomaly_ids': list(self.cache.keys())
        }

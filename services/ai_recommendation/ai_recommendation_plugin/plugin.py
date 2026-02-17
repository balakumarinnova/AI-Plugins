"""
AI Recommendation Plugin - Main Interface

Production-ready plugin for generating AI-powered inventory recommendations.
Accepts JSON input and returns JSON output directly (optimized for integration).
"""

import json
import logging
from typing import Dict, Any, Optional, Union
from pathlib import Path
from datetime import datetime

from .config import Config
from .services.llm_service import LLMService
from .utils.json_validator import JSONValidator, ValidationError
from .utils.new_prompt_builder import NewPromptBuilder

logger = logging.getLogger(__name__)


class RecommendationPlugin:
    """
    Main plugin interface for AI-powered inventory recommendations
    
    Usage:
        # Initialize
        plugin = RecommendationPlugin(config)
        
        # Get recommendations from JSON dict
        recommendations = plugin.get_recommendations(input_data=json_dict)
        
        # Get recommendations from JSON file
        recommendations = plugin.get_recommendations(input_file="input.json")
        
        # Optionally save output to file
        recommendations = plugin.get_recommendations(
            input_data=json_dict,
            output_file="output.json"
        )
    """
    
    def __init__(self, config: Optional[Config] = None, llm_service: Optional[LLMService] = None):
        """
        Initialize recommendation plugin
        
        Args:
            config: Configuration object (if None, loads from environment)
            llm_service: Optional LLM service instance (for dependency injection/testing)
        """
        self.config = config or Config.from_env()
        self.llm_service = llm_service or LLMService(self.config)
        self.validator = JSONValidator()
        self.prompt_builder = NewPromptBuilder()
        self.cache = {} if self.config.enable_caching else None
        
        logger.info("RecommendationPlugin initialized")
        logger.info(f"LLM Provider: {self.config.llm.provider}")
        logger.info(f"LLM Model: {self.config.llm.model}")
        logger.info(f"Caching: {'Enabled' if self.cache is not None else 'Disabled'}")
    
    def get_recommendations(
        self,
        input_data: Optional[Union[Dict[str, Any], list, str]] = None,
        input_file: Optional[str] = None,
        output_file: Optional[str] = None,
        validate: bool = True,
        use_cache: bool = True
    ) -> Dict[str, Any]:
        """
        Generate recommendations from JSON input (array format)
        
        Args:
            input_data: Input JSON as array of anomalies, dict, or JSON string
            input_file: Path to input JSON file (alternative to input_data)
            output_file: Optional path to save output JSON
            validate: Whether to validate input format (default: True)
            use_cache: Whether to use cached results if available (default: True)
            
        Returns:
            Recommendations as JSON dict
            
        Raises:
            ValidationError: If input validation fails
            ValueError: If neither input_data nor input_file provided
            Exception: If LLM API call fails
        """
        start_time = datetime.now()
        
        # Load input data
        if input_file:
            logger.info(f"Loading input from file: {input_file}")
            input_data = self._load_json_file(input_file)
        elif input_data is None:
            raise ValueError("Either input_data or input_file must be provided")
        
        # Parse if string
        if isinstance(input_data, str):
            input_data = json.loads(input_data)
        
        # Handle array format - extract first anomaly
        if isinstance(input_data, list):
            if len(input_data) == 0:
                raise ValueError("Input array is empty")
            logger.info(f"Received array with {len(input_data)} anomaly/anomalies, processing first one")
            input_data = input_data[0]  # Process first anomaly
        
        # Validate input
        if validate:
            logger.info("Validating input JSON format...")
            try:
                self.validator.validate(input_data)
                logger.info("✓ Input validation successful")
            except ValidationError as e:
                logger.error(f"✗ Input validation failed: {str(e)}")
                raise
        
        anomaly_id = input_data.get('anomaly_id', 'unknown')
        
        # Check cache
        if use_cache and self.cache is not None and anomaly_id in self.cache:
            logger.info(f"Returning cached recommendations for {anomaly_id}")
            cached_result = self.cache[anomaly_id]
            
            # Save to file if requested
            if output_file:
                self._save_json_file(cached_result, output_file)
            
            return cached_result
        
        try:
            # Build prompt
            logger.info(f"Building prompt for anomaly {anomaly_id}...")
            prompt = self.prompt_builder.build(input_data)
            
            # Save prompt to file for inspection
            prompt_file = "llm_prompt.txt"
            try:
                with open(prompt_file, 'w', encoding='utf-8') as f:
                    f.write(prompt)
                logger.info(f"Prompt saved to {prompt_file} for inspection")
            except Exception as e:
                logger.warning(f"Could not save prompt to file: {e}")
            
            # Generate recommendations using LLM
            logger.info(f"Calling LLM API to generate recommendations...")
            recommendations = self._call_llm(prompt)
            
            # Add metadata
            recommendations['anomaly_id'] = anomaly_id
            recommendations['generated_at'] = datetime.utcnow().isoformat()
            recommendations['processing_time_seconds'] = (datetime.now() - start_time).total_seconds()
            
            # Cache the result
            if self.cache is not None:
                self.cache[anomaly_id] = recommendations
                logger.info(f"Cached recommendations for {anomaly_id}")
            
            # Save to file if requested
            if output_file:
                self._save_json_file(recommendations, output_file)
                logger.info(f"Saved recommendations to {output_file}")
            
            elapsed = (datetime.now() - start_time).total_seconds()
            logger.info(f"✓ Recommendations generated successfully in {elapsed:.2f}s")
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Failed to generate recommendations for {anomaly_id}: {str(e)}")
            raise
    
    def _call_llm(self, prompt: str) -> Dict[str, Any]:
        """
        Call LLM service with error handling
        
        Args:
            prompt: Formatted prompt string
            
        Returns:
            Parsed JSON response from LLM
        """
        # Create a minimal context for the LLM service
        # (The new prompt builder includes everything in the prompt itself)
        context = {'prompt': prompt}
        
        # Call LLM service
        if self.llm_service.provider == "azure_openai":
            response = self.llm_service._call_azure_openai(prompt)
        elif self.llm_service.provider == "gemini":
            response = self.llm_service._call_gemini(prompt)
        else:
            raise ValueError(f"Unsupported LLM provider: {self.llm_service.provider}")
        
        # Parse JSON response
        try:
            # Clean response (remove markdown code blocks if present)
            cleaned_response = response.strip()
            if cleaned_response.startswith('```json'):
                cleaned_response = cleaned_response[7:]
            if cleaned_response.startswith('```'):
                cleaned_response = cleaned_response[3:]
            if cleaned_response.endswith('```'):
                cleaned_response = cleaned_response[:-3]
            cleaned_response = cleaned_response.strip()
            
            recommendations = json.loads(cleaned_response)
            return recommendations
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {str(e)}")
            logger.error(f"Response preview: {response[:500]}...")
            raise ValueError("LLM did not return valid JSON")
    
    def _load_json_file(self, file_path: str) -> Dict[str, Any]:
        """Load JSON from file"""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"Input file not found: {file_path}")
        
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _save_json_file(self, data: Dict[str, Any], file_path: str):
        """Save JSON to file"""
        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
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
    
    def get_schema_info(self) -> Dict[str, Any]:
        """
        Get input JSON schema information
        
        Returns:
            Dictionary with schema details
        """
        return self.validator.get_schema_info()


# Convenience function for quick usage
def get_recommendations(
    input_data: Optional[Union[Dict[str, Any], list, str]] = None,
    input_file: Optional[str] = None,
    output_file: Optional[str] = None,
    config: Optional[Config] = None
) -> Dict[str, Any]:
    """
    Convenience function to get recommendations without creating plugin instance
    
    Args:
        input_data: Input JSON as array of anomalies, dict, or JSON string
        input_file: Path to input JSON file
        output_file: Optional path to save output JSON
        config: Optional configuration object
        
    Returns:
        Recommendations as JSON dict
    """
    plugin = RecommendationPlugin(config=config)
    return plugin.get_recommendations(
        input_data=input_data,
        input_file=input_file,
        output_file=output_file
    )

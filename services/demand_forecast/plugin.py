"""
Demand Forecast Plugin - Main Interface
JSON input/output interface for demand forecasting
"""

import json
import time
from forecaster import Forecaster
from ai_explainer import AIExplainer


class DemandForecastPlugin:
    """Main plugin interface for demand forecasting"""
    
    def __init__(self, models_dir='./models/', data_path='./data/raw/master_data_dummy.csv'):
        """Initialize the plugin"""
        print("="*80)
        print("DEMAND FORECAST PLUGIN")
        print("="*80)
        
        # Initialize forecaster
        self.forecaster = Forecaster(models_dir, data_path)
        self.forecaster.load_best_model()
        
        # Initialize AI explainer
        self.ai_explainer = AIExplainer()
        
        print("="*80)
        print("✓ Plugin initialized and ready")
        print("="*80)
    
    def validate_input(self, input_json):
        """Validate input JSON schema"""
        
        # Check if input is a dictionary
        if not isinstance(input_json, dict):
            return False, "Input must be a JSON object (dictionary)"
        
        # Check required field
        if 'part_number' not in input_json:
            return False, "Missing required field: part_number"
        
        # Validate part_number type
        if not isinstance(input_json['part_number'], str):
            return False, "part_number must be a string"
        
        # Validate optional fields
        if 'serial_number' in input_json and not isinstance(input_json['serial_number'], str):
            return False, "serial_number must be a string"
        
        if 'include_ai_explanation' in input_json and not isinstance(input_json['include_ai_explanation'], bool):
            return False, "include_ai_explanation must be a boolean"
        
        return True, "Valid"
    
    def process(self, input_json):
        """
        Main processing method - accepts JSON input and returns JSON output
        
        Args:
            input_json (dict): Input JSON object with:
                - part_number (str, required): Part number to forecast
                - serial_number (str, optional): Specific serial number
                - include_ai_explanation (bool, optional): Include AI explanation (default: True)
        
        Returns:
            dict: Output JSON object with forecast results
        """
        
        start_time = time.time()
        
        # Validate input
        is_valid, message = self.validate_input(input_json)
        if not is_valid:
            return {
                'status': 'error',
                'error': message,
                'error_type': 'validation_error'
            }
        
        # Extract parameters
        part_number = input_json['part_number']
        serial_number = input_json.get('serial_number', None)
        include_ai_explanation = input_json.get('include_ai_explanation', True)
        
        try:
            # Generate forecast
            forecast_result = self.forecaster.predict_demand_date(part_number, serial_number)
            
            # Check if forecast was successful
            if forecast_result.get('status') == 'error':
                return forecast_result
            
            # Generate AI explanation if requested
            if include_ai_explanation:
                print("Generating AI explanation...")
                ai_explanation = self.ai_explainer.generate_explanation(forecast_result)
                forecast_result['ai_explanation'] = ai_explanation
            
            # Add processing time to metadata
            processing_time_ms = int((time.time() - start_time) * 1000)
            forecast_result['metadata']['processing_time_ms'] = processing_time_ms
            
            return forecast_result
            
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'error_type': 'processing_error',
                'part_number': part_number
            }
    
    def process_json_string(self, input_json_string):
        """
        Process JSON string input (for REST API integration)
        
        Args:
            input_json_string (str): JSON string
        
        Returns:
            str: JSON string output
        """
        try:
            input_json = json.loads(input_json_string)
            result = self.process(input_json)
            return json.dumps(result, indent=2)
        except json.JSONDecodeError as e:
            error_result = {
                'status': 'error',
                'error': f'Invalid JSON: {str(e)}',
                'error_type': 'json_parse_error'
            }
            return json.dumps(error_result, indent=2)


def main():
    """Demo usage of the plugin"""
    
    # Initialize plugin
    plugin = DemandForecastPlugin()
    
    print("\n" + "="*80)
    print("PLUGIN DEMO - Testing with sample input")
    print("="*80)
    
    # Test Case 1: Basic forecast with AI explanation
    print("\nTest Case 1: Basic forecast with AI explanation")
    print("-"*80)
    
    input_data = {
        "part_number": "PN-125-5506-A",
        "include_ai_explanation": True
    }
    
    print(f"Input: {json.dumps(input_data, indent=2)}")
    print("\nProcessing...")
    
    result = plugin.process(input_data)
    
    print("\nOutput:")
    print(json.dumps(result, indent=2))
    
    print("\n" + "="*80)
    print("DEMO COMPLETE")
    print("="*80)


if __name__ == "__main__":
    main()

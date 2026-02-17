"""
Test Plugin - Test the demand forecast plugin with various inputs
"""

import json
from plugin import DemandForecastPlugin


def test_plugin():
    """Test the plugin with various scenarios"""
    
    print("="*80)
    print("DEMAND FORECAST PLUGIN - TEST SUITE")
    print("="*80)
    
    # Initialize plugin
    plugin = DemandForecastPlugin()
    
    # Test cases
    test_cases = [
        {
            "name": "Test 1: Basic forecast with AI explanation",
            "input": {
                "part_number": "PN-125-5506-A",
                "include_ai_explanation": True
            }
        },
        {
            "name": "Test 2: Forecast without AI explanation (faster)",
            "input": {
                "part_number": "PN-125-5506-A",
                "include_ai_explanation": False
            }
        },
        {
            "name": "Test 3: Forecast with serial number",
            "input": {
                "part_number": "PN-125-5506-A",
                "serial_number": "SN-394846763",
                "include_ai_explanation": True
            }
        },
        {
            "name": "Test 4: Different part number",
            "input": {
                "part_number": "AN-559-5557",
                "include_ai_explanation": True
            }
        },
        {
            "name": "Test 5: Invalid part number (error handling)",
            "input": {
                "part_number": "INVALID-PART-123",
                "include_ai_explanation": False
            }
        }
    ]
    
    # Run tests
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{'='*80}")
        print(f"{test_case['name']}")
        print("="*80)
        
        print(f"\nInput:")
        print(json.dumps(test_case['input'], indent=2))
        
        print(f"\nProcessing...")
        result = plugin.process(test_case['input'])
        
        print(f"\nOutput:")
        if result['status'] == 'success':
            # Print summary
            print(f"Status: {result['status']}")
            print(f"Part: {result['part_information']['part_number']} - {result['part_information']['description']}")
            print(f"Predicted Date: {result['forecast_prediction']['predicted_date']}")
            print(f"Days Until Demand: {result['forecast_prediction']['days_until_demand']}")
            print(f"Confidence: {result['forecast_prediction']['confidence_score']}% ({result['forecast_prediction']['confidence_level']})")
            print(f"Quantity: {result['forecast_prediction']['demand_quantity']} units")
            print(f"Processing Time: {result['metadata']['processing_time_ms']}ms")
            
            if 'ai_explanation' in result:
                print(f"\nAI Summary: {result['ai_explanation']['executive_summary'][:100]}...")
        else:
            print(f"Status: {result['status']}")
            print(f"Error: {result['error']}")
        
        # Save full output to file
        output_file = f"test_output_{i}.json"
        with open(output_file, 'w') as f:
            json.dump(result, f, indent=2)
        print(f"\nFull output saved to: {output_file}")
    
    print("\n" + "="*80)
    print("TEST SUITE COMPLETE")
    print("="*80)


if __name__ == "__main__":
    test_plugin()

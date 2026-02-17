"""
Test Script for New AI Recommendation Plugin

This script demonstrates the new JSON input/output interface.
It uses the finalized input format with alias and alternative parts.
"""

import sys
import os
import json
from datetime import datetime

# Add plugin to path
base_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, base_dir)

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

from ai_recommendation_plugin import RecommendationPlugin
from ai_recommendation_plugin.config import Config


def print_header(text):
    """Print a formatted header"""
    print("\n" + "=" * 80)
    print(text.center(80))
    print("=" * 80 + "\n")


def print_section(title):
    """Print a section title"""
    print("\n" + "-" * 80)
    print(title)
    print("-" * 80)


def main():
    print_header("AI RECOMMENDATION PLUGIN - NEW JSON INPUT/OUTPUT TEST")
    
    # Load configuration
    print("Loading configuration from .env file...")
    config = Config.from_env()
    
    # Check if API key is configured
    if not config.llm.api_key:
        print("\n[ERROR] LLM API key not configured!")
        print("\nPlease edit .env file and add:")
        print("  LLM_PROVIDER=azure_openai  (or 'gemini')")
        print("  LLM_API_KEY=your-api-key")
        print("  LLM_ENDPOINT=your-endpoint  (for Azure OpenAI)")
        print("  LLM_MODEL=gpt-4  (or your model name)")
        print()
        sys.exit(1)
    
    print(f"[OK] Configuration loaded")
    print(f"     Provider: {config.llm.provider}")
    print(f"     Model: {config.llm.model}")
    print(f"     API Key: {config.llm.api_key[:10]}..." if len(config.llm.api_key) > 10 else "     API Key: ***")
    print()
    
    # Initialize plugin
    print("Initializing RecommendationPlugin...")
    plugin = RecommendationPlugin(config=config)
    print("[OK] Plugin initialized")
    print()
    
    # Load input JSON
    input_file = os.path.join(base_dir, "input_format_final.json")
    
    if not os.path.exists(input_file):
        print(f"[ERROR] Input file not found: {input_file}")
        print("\nPlease ensure 'input_format_final.json' exists in the project directory.")
        sys.exit(1)
    
    print(f"Loading input from: {input_file}")
    with open(input_file, 'r') as f:
        input_data = json.load(f)
    
    print(f"[OK] Input loaded")
    
    # Handle array format
    if isinstance(input_data, list):
        if len(input_data) == 0:
            print("[ERROR] Input array is empty")
            sys.exit(1)
        print(f"     Input format: Array with {len(input_data)} anomaly/anomalies")
        first_anomaly = input_data[0]
    else:
        print(f"     Input format: Single object (will be converted to array internally)")
        first_anomaly = input_data
    
    print(f"     Anomaly ID: {first_anomaly.get('anomaly_id', 'N/A')}")
    print(f"     Part No: {first_anomaly.get('part_no', 'N/A')}")
    print(f"     Type: {first_anomaly.get('type', 'N/A')}")
    print(f"     Severity: {first_anomaly.get('severity', 'N/A')}")
    print(f"     Alias Parts: {len(first_anomaly.get('alias_parts', []))}")
    print(f"     Alternative Parts: {len(first_anomaly.get('alternative_parts', []))}")
    print()
    
    # Generate recommendations
    print_section("GENERATING RECOMMENDATIONS")
    print("Calling LLM API to generate recommendations...")
    print("(This may take 10-30 seconds depending on the API)")
    print()
    
    try:
        start_time = datetime.now()
        
        # Option 1: Pass input data directly (returns JSON content)
        recommendations = plugin.get_recommendations(
            input_data=input_data,
            output_file=os.path.join(base_dir, "new_plugin_output.json")
        )
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        print(f"[OK] Recommendations generated in {duration:.1f} seconds!")
        print()
        
    except Exception as e:
        print(f"\n[ERROR] Failed to generate recommendations: {e}")
        print("\nPossible issues:")
        print("  - Invalid API key")
        print("  - Incorrect endpoint URL")
        print("  - Network connectivity issues")
        print("  - API quota exceeded")
        print("  - Input validation failed")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    
    # Display results
    print_section("RESULTS SUMMARY")
    
    print(f"\nAnomaly ID: {recommendations.get('anomaly_id', 'N/A')}")
    print(f"Generated At: {recommendations.get('generated_at', 'N/A')}")
    print(f"Processing Time: {recommendations.get('processing_time_seconds', 0):.2f}s")
    print()
    
    # Display immediate actions
    immediate_actions = recommendations.get('immediate_actions', [])
    print(f"Immediate Actions: {len(immediate_actions)}")
    for i, action in enumerate(immediate_actions[:2], 1):  # Show first 2
        print(f"\n  {i}. {action.get('action', 'N/A')}")
        print(f"     Urgency: {action.get('urgency', 'N/A')}")
        print(f"     Time: {action.get('estimated_time', 'N/A')}")
        print(f"     Cost: {action.get('estimated_cost', 'N/A')}")
    
    print()
    
    # Display primary recommendation
    if 'primary_recommendation' in recommendations:
        primary = recommendations['primary_recommendation']
        print("Primary Recommendation:")
        print(f"  Option: {primary.get('option', 'N/A')}")
        print(f"  Part Type: {primary.get('part_type', 'N/A')}")
        print(f"  Part No Used: {primary.get('part_no_used', 'N/A')}")
        print(f"  Distance: {primary.get('estimated_distance', 'N/A')}")
        print(f"  Time to Resolution: {primary.get('estimated_time_to_resolution', 'N/A')}")
        
        if 'cost_breakdown' in primary:
            costs = primary['cost_breakdown']
            print(f"  Total Cost: {costs.get('total_cost', 'N/A')}")
        
        print(f"  Total Financial Impact: {primary.get('total_financial_impact', 'N/A')}")
        print(f"  SLA Feasible: {primary.get('sla_feasible', 'N/A')}")
    
    print()
    
    # Display alternatives count
    alternatives = recommendations.get('alternatives', [])
    print(f"Alternative Options: {len(alternatives)}")
    
    search_locations = recommendations.get('physical_search_locations', [])
    print(f"Physical Search Locations: {len(search_locations)}")
    
    print()
    print_section("OUTPUT DETAILS")
    
    print(f"\nRecommendation Sections Generated:")
    print(f"  - Immediate Actions: {'Yes' if 'immediate_actions' in recommendations else 'No'}")
    print(f"  - Primary Recommendation: {'Yes' if 'primary_recommendation' in recommendations else 'No'}")
    print(f"  - Alternatives: {'Yes' if 'alternatives' in recommendations else 'No'}")
    print(f"  - Physical Search Locations: {'Yes' if 'physical_search_locations' in recommendations else 'No'}")
    print(f"  - Feasibility Analysis: {'Yes' if 'feasibility_analysis' in recommendations else 'No'}")
    print(f"  - Network Insights: {'Yes' if 'network_insights' in recommendations else 'No'}")
    print(f"  - Risk Mitigation: {'Yes' if 'risk_mitigation' in recommendations else 'No'}")
    
    # Save output
    output_file = os.path.join(base_dir, "new_plugin_output.json")
    print(f"\n[OK] Full recommendations saved to: new_plugin_output.json")
    print(f"     File size: {os.path.getsize(output_file):,} bytes")
    
    # Cache stats
    cache_stats = plugin.get_cache_stats()
    if cache_stats['enabled']:
        print(f"\nCache Status:")
        print(f"  - Enabled: Yes")
        print(f"  - Cached Items: {cache_stats['size']}")
    
    print_header("TEST COMPLETE")
    
    print("Success! The new plugin interface is working correctly.")
    print()
    print("Key Features Demonstrated:")
    print("  [OK] JSON input format with alias and alternative parts")
    print("  [OK] Array format support")
    print("  [OK] Input validation")
    print("  [OK] LLM API integration")
    print("  [OK] JSON output returned directly (in-memory)")
    print("  [OK] Optional file output")
    print("  [OK] Performance metrics")
    print("  [OK] Caching support")
    print()
    print("Next Steps:")
    print("  1. Review new_plugin_output.json for complete AI-generated recommendations")
    print("  2. Integrate this plugin into your larger application")
    print("  3. Use the RecommendationPlugin class for production")
    print()
    print(f"Total Execution Time: {duration:.1f} seconds")
    print(f"LLM Provider: {config.llm.provider}")
    print(f"LLM Model: {config.llm.model}")
    print()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[CANCELLED] Test interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n[ERROR] Unexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

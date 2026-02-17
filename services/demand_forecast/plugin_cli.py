import argparse
import sys
import json
from plugin import DemandForecastPlugin

def main():
    parser = argparse.ArgumentParser(description='Demand Forecast Plugin CLI')
    parser.add_argument('--input', type=str, help='JSON input string (e.g., \'{"part_number": "PN-123"}\')')
    parser.add_argument('--file', type=str, help='Path to JSON input file')
    
    args = parser.parse_args()
    
    # Initialize plugin (quietly)
    try:
        # We suppress stdout during initialization to keep output clean for piping
        # In a real CLI we might want logging, but here we want simple JSON out
        plugin = DemandForecastPlugin() 
        
        input_data = None
        
        if args.input:
            input_data = args.input
        elif args.file:
            with open(args.file, 'r') as f:
                input_data = f.read()
        else:
            # Check if there is data in stdin
            if not sys.stdin.isatty():
                input_data = sys.stdin.read()
        
        if not input_data:
            print(json.dumps({
                "status": "error", 
                "error": "No input provided. Use --input, --file, or pipe JSON to stdin."
            }, indent=2))
            return

        # Process
        result_json_string = plugin.process_json_string(input_data)
        
        # Print ONLY the result json to stdout
        print(result_json_string)
        
    except Exception as e:
        print(json.dumps({
            "status": "error",
            "error": str(e)
        }, indent=2))

if __name__ == "__main__":
    main()

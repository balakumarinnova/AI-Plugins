import os
import sys

# Resolve paths relative to this script's directory (not CWD)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from flask import Flask, request, jsonify
from plugin import DemandForecastPlugin

app = Flask(__name__)

# Initialize plugin globally to load models once on startup
print("Initializing Demand Forecast Microservice...")
plugin = DemandForecastPlugin(
    models_dir=os.path.join(BASE_DIR, 'models'),
    data_path=os.path.join(BASE_DIR, 'data', 'raw', 'master_data_dummy.csv')
)

@app.route('/predict', methods=['POST'])
def predict():
    """
    API Endpoint for Demand Prediction
    Input: JSON object (part_number, serial_number, etc.)
    Output: JSON forecast result
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({
                "status": "error", 
                "error": "No JSON input provided"
            }), 400
            
        # Process using the plugin
        result = plugin.process(data)
        
        # Return result with appropriate status code
        status_code = 400 if result.get('status') == 'error' else 200
        return jsonify(result), status_code
        
    except Exception as e:
        return jsonify({
            "status": "error", 
            "error": str(e),
            "error_type": "server_error"
        }), 500

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "service": "demand-forecast-plugin"}), 200

@app.route('/', methods=['GET'])
def index():
    """Root endpoint"""
    return jsonify({
        "message": "Demand Forecast API is running",
        "endpoints": {
            "health": "/health (GET)",
            "predict": "/predict (POST)"
        }
    }), 200

if __name__ == '__main__':
    # Run server
    port = int(os.environ.get('PORT', 5002))
    app.run(host='0.0.0.0', port=port)

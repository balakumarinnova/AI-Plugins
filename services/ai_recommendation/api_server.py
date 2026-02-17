from flask import Flask, request, jsonify
from ai_recommendation_plugin import RecommendationPlugin
import logging
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
plugin = RecommendationPlugin()
 
logging.basicConfig(level=logging.INFO)
 
@app.route('/', methods=['GET'])
def index():
    return jsonify({
        "message": "AI Recommendation API Server",
        "endpoints": {
            "/health": "GET - Health check",
            "/api/recommendations": "POST - Get recommendations (requires JSON input)"
        }
    }), 200

@app.route('/api/recommendations', methods=['POST'])
def get_recommendations():
    try:
        input_data = request.get_json()
       
        # Validate input
        if not input_data:
            return jsonify({"error": "No input data provided"}), 400
       
        # Get recommendations
        recommendations = plugin.get_recommendations(input_data=input_data)
       
        return jsonify(recommendations), 200
       
    except Exception as e:
        logging.error(f"Error: {str(e)}")
        return jsonify({"error": str(e)}), 500
 
@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy"}), 200
 
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=False)
 
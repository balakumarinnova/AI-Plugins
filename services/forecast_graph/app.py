"""
Flask application for Forecast Graph Data API
Provides REST API endpoints returning JSON data for frontend chart rendering.

The .NET/React frontend uses this JSON to render graphs on the client side.
"""
import os
import sys

# Resolve imports relative to this script's directory (not CWD)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, jsonify, request
from flask_cors import CORS
from config import Config
from data_processor import DataProcessor

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)
CORS(app, origins=Config.CORS_ORIGINS)

# Initialize components
config = Config()
data_processor = DataProcessor(config.DATA_FILE)

# Load data on startup
try:
    data_processor.load_data(max_rows=config.MAX_ROWS)
    print(f"[OK] Data loaded successfully: {len(data_processor.df)} records")
except Exception as e:
    print(f"[ERROR] Error loading data: {e}")


@app.route('/')
def index():
    """Root endpoint with API information"""
    return jsonify({
        "service": "Forecast Graph Data API",
        "version": "2.0.0",
        "description": "Returns forecast data as JSON for frontend chart rendering",
        "endpoints": {
            "GET  /api/parts": "List of unique part numbers",
            "GET  /api/stats": "Summary statistics",
            "GET  /api/forecast": "Get forecast chart data (JSON)",
            "POST /api/forecast": "Get forecast chart data with filters (JSON)",
            "GET  /health": "Health check",
        }
    })


@app.route('/api/parts', methods=['GET'])
def get_parts():
    """Get list of unique part numbers"""
    try:
        parts = data_processor.get_unique_parts()
        return jsonify({
            'success': True,
            'parts': parts,
            'count': len(parts)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get summary statistics"""
    try:
        stats = data_processor.get_summary_stats()
        return jsonify({
            'success': True,
            'stats': stats
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/forecast', methods=['GET', 'POST'])
def get_forecast():
    """
    Get forecast chart data as JSON.

    Query parameters (GET) or JSON body (POST):
    - part_number: Filter by part number (optional)
    - start_date: Start date YYYY-MM-DD (optional)
    - end_date: End date YYYY-MM-DD (optional)

    Response JSON:
    {
        "success": true,
        "data": [
            { "date": "2023-01-01", "actual": 3, "lower_bound": 1, "upper_bound": 9 },
            { "date": "2023-01-08", "actual": 4, "lower_bound": 1, "upper_bound": 9 },
            ...
        ]
    }
    """
    try:
        # Get parameters from query string or JSON body
        if request.method == 'POST':
            params = request.get_json() or {}
        else:
            params = request.args.to_dict()

        part_number = params.get('part_number')
        start_date = params.get('start_date')
        end_date = params.get('end_date')

        # Get raw forecast data from the data processor
        raw = data_processor.get_forecast_data(
            part_number=part_number,
            start_date=start_date,
            end_date=end_date
        )

        # Zip parallel arrays into per-date objects
        data = [
            {
                'date': date,
                'actual': actual,
                'lower_bound': lower,
                'upper_bound': upper,
            }
            for date, actual, lower, upper in zip(
                raw.get('timestamps', []),
                raw.get('actual', []),
                raw.get('lower_bound', []),
                raw.get('upper_bound', []),
            )
        ]

        return jsonify({
            'success': True,
            'data': data,
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'Forecast Graph Data API',
        'version': '2.0.0',
        'data_loaded': data_processor.df is not None,
        'records': len(data_processor.df) if data_processor.df is not None else 0,
    })


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        'success': False,
        'error': 'Endpoint not found'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({
        'success': False,
        'error': 'Internal server error'
    }), 500


if __name__ == '__main__':
    port = int(os.environ.get('PORT', config.PORT))
    print(f"""
    ==========================================================
       Forecast Graph Data API
       Running on http://{config.HOST}:{port}
    ==========================================================

    API Endpoints:
    • GET  /                    - API info
    • GET  /api/parts           - List of part numbers
    • GET  /api/stats           - Summary statistics
    • GET  /api/forecast        - Get forecast chart data (JSON)
    • POST /api/forecast        - Get forecast with filters (JSON)
    • GET  /health              - Health check

    Press Ctrl+C to stop
    """)

    app.run(
        host=config.HOST,
        port=port,
        debug=config.DEBUG
    )

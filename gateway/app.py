"""
API Gateway - Central entry point for all AI Plugin microservices.
Routes requests to the appropriate service based on URL prefix.

Services:
  - AI Recommendation  → port 5001
  - Demand Forecast    → port 5002
  - Forecast Graph     → port 5003
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

# Service registry - configure via environment or use defaults
SERVICES = {
    "recommendation": os.getenv("RECOMMENDATION_SERVICE_URL", "http://localhost:5001"),
    "forecast": os.getenv("FORECAST_SERVICE_URL", "http://localhost:5002"),
    "graph": os.getenv("GRAPH_SERVICE_URL", "http://localhost:5003"),
}


def proxy_request(service_url, path):
    """Forward a request to the target service and return its response."""
    target_url = f"{service_url}/{path}"
    try:
        resp = requests.request(
            method=request.method,
            url=target_url,
            headers={k: v for k, v in request.headers if k.lower() != "host"},
            data=request.get_data(),
            params=request.args,
            timeout=120,
        )
        return resp.content, resp.status_code, dict(resp.headers)
    except requests.ConnectionError:
        return jsonify({"error": f"Service unavailable: {target_url}"}), 503
    except requests.Timeout:
        return jsonify({"error": f"Service timeout: {target_url}"}), 504


# ──────────────────────────────────────────────
# Route: AI Recommendation Service
# ──────────────────────────────────────────────
@app.route("/api/recommendation", defaults={"path": ""}, methods=["GET", "POST"])
@app.route("/api/recommendation/<path:path>", methods=["GET", "POST"])
def recommendation_proxy(path):
    """Proxy to AI Recommendation service (port 5001)"""
    # Map gateway paths to service paths
    if path == "" and request.method == "POST":
        path = "api/recommendations"
    elif path == "health":
        path = "health"
    return proxy_request(SERVICES["recommendation"], path)


# ──────────────────────────────────────────────
# Route: Demand Forecast Service
# ──────────────────────────────────────────────
@app.route("/api/forecast", defaults={"path": ""}, methods=["GET", "POST"])
@app.route("/api/forecast/<path:path>", methods=["GET", "POST"])
def forecast_proxy(path):
    """Proxy to Demand Forecast service (port 5002)"""
    if path == "" and request.method == "POST":
        path = "predict"
    elif path == "health":
        path = "health"
    return proxy_request(SERVICES["forecast"], path)


# ──────────────────────────────────────────────
# Route: Forecast Graph Service
# ──────────────────────────────────────────────
@app.route("/api/graph", defaults={"path": ""}, methods=["GET", "POST"])
@app.route("/api/graph/<path:path>", methods=["GET", "POST"])
def graph_proxy(path):
    """Proxy to Forecast Graph Data API (port 5003)"""
    # Map gateway paths → service internal paths
    path_map = {
        "parts": "api/parts",
        "stats": "api/stats",
        "forecast": "api/forecast",
        "health": "health",
    }
    service_path = path_map.get(path, path)
    return proxy_request(SERVICES["graph"], service_path)


# ──────────────────────────────────────────────
# Health Check - Aggregated
# ──────────────────────────────────────────────
@app.route("/health", methods=["GET"])
def health():
    """Aggregated health check across all services."""
    status = {"gateway": "healthy"}
    overall_healthy = True

    for name, url in SERVICES.items():
        try:
            resp = requests.get(f"{url}/health", timeout=5)
            status[name] = "healthy" if resp.status_code == 200 else "unhealthy"
        except Exception:
            status[name] = "unavailable"
            overall_healthy = False

    return jsonify({
        "status": "healthy" if overall_healthy else "degraded",
        "services": status,
    }), 200 if overall_healthy else 207


@app.route("/", methods=["GET"])
def index():
    """API Gateway root endpoint with service map."""
    return jsonify({
        "message": "AI Plugins API Gateway",
        "version": "1.0.0",
        "services": {
            "AI Recommendation": "/api/recommendation  (POST - Get recommendations)",
            "Demand Forecast": "/api/forecast  (POST - Get demand predictions)",
            "Forecast Graph": "/api/graph  (GET/POST - JSON forecast data)",
        },
        "health": "/health  (GET - Aggregated health check)",
    })


if __name__ == "__main__":
    port = int(os.getenv("GATEWAY_PORT", 5000))
    print(f"""
    ══════════════════════════════════════════════════
       AI Plugins API Gateway
       Running on http://0.0.0.0:{port}
    ══════════════════════════════════════════════════

    Routes:
    • POST /api/recommendation    → AI Recommendation (:{SERVICES['recommendation'].split(':')[-1]})
    • POST /api/forecast          → Demand Forecast   (:{SERVICES['forecast'].split(':')[-1]})
    • GET  /api/graph/forecast    → Forecast Graph    (:{SERVICES['graph'].split(':')[-1]})
    • GET  /api/graph/parts       → Part numbers list
    • GET  /api/graph/stats       → Summary statistics
    • GET  /health                → Aggregated health check

    Press Ctrl+C to stop
    """)
    app.run(host="0.0.0.0", port=port, debug=False)

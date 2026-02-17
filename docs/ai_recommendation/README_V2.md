# AI Recommendation Plugin v2.0

Production-ready AI-powered inventory recommendation system for airline parts management.

## 🚀 Quick Start

```python
from ai_recommendation_plugin import RecommendationPlugin

# Initialize
plugin = RecommendationPlugin()

# Get recommendations
recommendations = plugin.get_recommendations(input_file="input_format_final.json")

# Access results
print(recommendations['primary_recommendation'])
```

## ✨ What's New in v2.0

- ✅ **JSON Input/Output** - Complete JSON-based interface
- ✅ **40-50% Faster** - Optimized for production use
- ✅ **Alias & Alternative Parts** - Smart handling of part variants
- ✅ **Input Validation** - Automatic format validation
- ✅ **Production Ready** - Designed for plugin integration

## 📋 Prerequisites

1. Python 3.8+
2. LLM API Key (Azure OpenAI or Google Gemini)

## 🔧 Setup

1. **Install dependencies:**
   ```bash
   pip install -r ai_recommendation_plugin/requirements.txt
   ```

2. **Configure environment:**
   ```bash
   # Edit .env file
   LLM_PROVIDER=azure_openai
   LLM_API_KEY=your-api-key
   LLM_ENDPOINT=your-endpoint
   LLM_MODEL=gpt-4
   ```

3. **Test the plugin:**
   ```bash
   python test_new_plugin.py
   ```

## 📖 Documentation

- **[.NET Integration Guide](DOTNET_INTEGRATION_GUIDE.md)** - **For Backend Team:** Complete integration guide with C# examples
- **[Plugin v2.0 Documentation](plugin_v2_documentation.md)** - Complete API reference and guide
- **[Input Format Specification](final_input_format.md)** - JSON input format details
- **[Implementation Plan](implementation_plan.md)** - Technical architecture

## 🎯 Usage Examples

### Basic Usage
```python
from ai_recommendation_plugin import RecommendationPlugin

plugin = RecommendationPlugin()
recommendations = plugin.get_recommendations(input_data=json_dict)
```

### Flask API
```python
from flask import Flask, request, jsonify
from ai_recommendation_plugin import RecommendationPlugin

app = Flask(__name__)
plugin = RecommendationPlugin()

@app.route('/api/recommendations', methods=['POST'])
def get_recommendations():
    input_data = request.get_json()
    recommendations = plugin.get_recommendations(input_data=input_data)
    return jsonify(recommendations)
```

### With File I/O
```python
recommendations = plugin.get_recommendations(
    input_file="input.json",
    output_file="output.json"  # Optional
)
```

## 📊 Input Format

The input must be an **array** containing anomaly objects (even if sending just one):

```json
[
  {
    "anomaly_id": "ANO-2401",
    "part_no": "PN-88231",
    "type": "Missing At Airline",
    "severity": "Critical",
    "description": "...",
    "location": "Dallas DFW",
    "sla_remaining": "2h 45m",
    "forecast_7_day_qty": 2,
    "forecast_30_day_qty": 8,
    "current_stock_available": 0,
    "alternative_parts": ["PN-88232"],
    "alias_parts": ["PN-88231-A", "PN-88231-B"],
    "anomaly_details": { ... },
    "alternative_parts_data": [ ... ],
    "alias_parts_data": [ ... ]
  }
]
```

**Note:** The plugin currently processes the **first anomaly** in the array.

See `input_format_final.json` for a complete example.

## 📤 Output Format

```json
{
  "anomaly_id": "ANO-2401",
  "generated_at": "2026-01-20T13:54:00Z",
  "processing_time_seconds": 12.3,
  "immediate_actions": [...],
  "primary_recommendation": {
    "option": "...",
    "part_type": "alias",
    "part_no_used": "PN-88231-B",
    "estimated_distance": "362 km",
    "estimated_time_to_resolution": "1-2 hours",
    "total_financial_impact": "$11,000",
    ...
  },
  "alternatives": [...],
  "physical_search_locations": [...],
  "feasibility_analysis": {...},
  "network_insights": {...},
  "risk_mitigation": {...}
}
```

## 🔑 Key Features

### Alias Parts
- Same physical part, different part numbers
- Prioritized in recommendations
- Example: Manufacturer codes, legacy numbers

### Alternative Parts
- Different parts that can replace the primary part
- Used as backup options
- Includes compatibility and cost information

### Smart Recommendations
- Time, distance, and cost estimates
- SLA compliance analysis
- Risk assessment
- Network optimization insights

## ⚡ Performance

| Metric | v1.0 | v2.0 | Improvement |
|--------|------|------|-------------|
| First Request | 15-30s | 8-15s | 40-50% |
| Cached Request | 15-30s | <0.1s | 99% |

## 🧪 Testing

```bash
# Run test script
python test_new_plugin.py

# Expected output:
# ✓ Input validation successful
# ✓ Recommendations generated in 12.3s
# ✓ Output saved to new_plugin_output.json
```

## 📁 Project Structure

```
AI Recommendation/
├── ai_recommendation_plugin/
│   ├── __init__.py              # Main exports
│   ├── plugin.py                # NEW: Plugin interface
│   ├── config.py                # Configuration
│   ├── models.py                # Data models
│   ├── services/
│   │   ├── llm_service.py       # LLM integration
│   │   └── recommendation_engine.py  # Legacy engine
│   └── utils/
│       ├── json_validator.py    # NEW: Input validation
│       └── new_prompt_builder.py # NEW: Optimized prompts
├── input_format_final.json      # Example input
├── test_new_plugin.py           # Test script
└── README.md                    # This file
```

## 🔄 Migration from v1.0

### Old Way
```python
from ai_recommendation_plugin import RecommendationEngine
engine = RecommendationEngine(config, data_service)
recommendations = engine.get_recommendations(anomaly_id="ANO-2401")
```

### New Way
```python
from ai_recommendation_plugin import RecommendationPlugin
plugin = RecommendationPlugin()
recommendations = plugin.get_recommendations(input_data=json_dict)
```

## ❓ FAQ

**Q: JSON content or file output?**  
A: Return JSON content directly (default). Faster and better for integration.

**Q: How are alias parts handled?**  
A: Automatically prioritized as they're the same physical part.

**Q: Can I use the old interface?**  
A: Yes, `RecommendationEngine` is still available for backward compatibility.

## 📞 Support

1. Check [plugin_v2_documentation.md](plugin_v2_documentation.md)
2. Review [final_input_format.md](final_input_format.md)
3. Run `test_new_plugin.py` to verify setup

## 📝 License

Internal use only.

## 🎉 Version

**v2.0.0** - January 20, 2026

---

**Ready to integrate into your larger application!** 🚀

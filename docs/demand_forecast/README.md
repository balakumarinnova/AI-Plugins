# Demand Forecast Plugin

AI-powered demand forecasting system for airline parts that predicts when parts will be needed and how many units are required.

## Overview

This plugin uses machine learning (4 time series algorithms) to forecast demand for airline parts based on:
- **RUL (Remaining Useful Life)** metrics
- **Health indices** and failure probabilities
- **Consumption patterns** and historical usage
- **70+ engineered features** from time series data

The system automatically selects the best model (Prophet, ARIMA, LSTM, or XGBoost) and provides:
- **Predicted demand date** with confidence interval
- **Quantity estimation**
- **Confidence scores** (0-100%)
- **AI-powered explanations** (optional) via Azure OpenAI GPT-4o

---

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Edit `.env` file with your Azure OpenAI credentials:

```env
AZURE_OPENAI_ENDPOINT=https://your-endpoint.openai.azure.com/
AZURE_OPENAI_API_KEY=your-api-key
AZURE_OPENAI_DEPLOYMENT=gpt-4o
```

### 3. Train Models (One-Time Setup)

```bash
python train_models.py
```

This will:
- Process data and engineer 70+ features
- Train 4 models (Prophet, ARIMA, LSTM, XGBoost)
- Auto-select the best model based on RMSE
- Save models to `./models/` directory

**Expected time:** 5-10 minutes

### 4. Use the Plugin

```python
from plugin import DemandForecastPlugin

# Initialize plugin
plugin = DemandForecastPlugin()

# Make a forecast
input_data = {
    "part_number": "AN-559-5557",
    "include_ai_explanation": True
}

result = plugin.process(input_data)
print(result)
```

---

## Input JSON Format

### Minimal Input (Required Field Only)

```json
{
  "part_number": "AN-559-5557"
}
```

### Full Input (All Optional Fields)

```json
{
  "part_number": "AN-559-5557",
  "serial_number": "SN-123456789",
  "include_ai_explanation": true
}
```

### Input Fields

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `part_number` | string | ✅ Yes | - | Part number from your data |
| `serial_number` | string | ❌ No | `null` | Specific serial number (optional) |
| `include_ai_explanation` | boolean | ❌ No | `true` | Include AI explanation or not |

---

## Output JSON Format

```json
{
  "status": "success",
  "part_information": {
    "part_number": "AN-559-5557",
    "description": "Inertial Reference Unit - Pneumatic",
    "ata_chapter": "34",
    "criticality": "Essential"
  },
  "forecast_prediction": {
    "predicted_date": "2026-03-21",
    "days_until_demand": 90,
    "date_range": {
      "start": "2026-03-14",
      "end": "2026-03-28"
    },
    "demand_quantity": 4,
    "confidence_score": 77.4,
    "confidence_level": "MEDIUM"
  },
  "current_status": {
    "rul_hours": 5842.0,
    "rul_percentage": 77.0,
    "health_index": 81.0,
    "failure_probability": 2.26,
    "stock_available": 5,
    "stock_status": "OEM Available"
  },
  "metadata": {
    "forecast_date": "2026-01-21 11:11:23",
    "model_used": "XGBOOST",
    "data_points": 1248,
    "processing_time_ms": 2340
  },
  "ai_explanation": {
    "executive_summary": "The forecast predicts...",
    "detailed_analysis": "This part is forecasted...",
    "action_plan": "- Short-Term: ...\n- Mid-Term: ...",
    "risk_assessment": "Ignoring this forecast risks..."
  }
}
```

---

## How It Works

### 1. Feature Engineering (70+ Features)

The system automatically generates features from historical data:

- **Numeric Features**: RUL hours/percentage, health index, failure probability, anomaly score
- **Time Features**: Month, quarter, seasonality, cyclical encodings
- **Lag Features**: Past 1, 2, 4, 8, 13 weeks of consumption
- **Rolling Statistics**: Mean, std, min, max over 4, 8, 13 week windows
- **Categorical Encodings**: Part criticality, maintenance type, stock status
- **Interaction Features**: RUL-health interactions, consumption-season patterns

### 2. Model Training & Selection

Four models are trained and evaluated:

| Model | Best For | Pros |
|-------|----------|------|
| **Prophet** | Business forecasting | Handles seasonality automatically |
| **ARIMA** | Short-term forecasts | Statistical rigor |
| **LSTM** | Long-term forecasts | Captures non-linear patterns |
| **XGBoost** | Multi-feature forecasting | Fast, accurate, feature importance |

The system automatically selects the model with the lowest RMSE.

### 3. Demand Prediction Logic

The forecaster predicts the next demand date using:

1. **RUL Analysis**: If RUL ≤ 20%, predict immediate demand (1-7 days)
2. **Consumption Pattern**: Calculate degradation rate based on usage
3. **Health Adjustment**: Accelerate timeline if failure probability > 2%
4. **Quantity Estimation**: Based on average monthly consumption
5. **Confidence Interval**: ±10% of predicted days (max ±7 days)

### 4. Confidence Score Calculation

```
confidence_score = (
    0.25 × data_quality +
    0.20 × pattern_consistency +
    0.20 × health_confidence +
    0.20 × anomaly_confidence +
    0.15 × rul_confidence
) × 100
```

**Confidence Levels:**
- `HIGH`: ≥80%
- `MEDIUM`: 60-79%
- `LOW`: <60%

### 5. AI Explanation (Optional)

If `include_ai_explanation: true`, the system uses Azure OpenAI GPT-4o to generate:
- **Executive Summary**: 2-3 sentence overview
- **Detailed Analysis**: Technical explanation
- **Action Plan**: Specific recommendations with timelines
- **Risk Assessment**: Consequences of ignoring the forecast

---

## Testing

Run the test suite:

```bash
python test_plugin.py
```

This will test:
- ✅ Basic forecast with AI explanation
- ✅ Forecast without AI (faster)
- ✅ Forecast with serial number
- ✅ Different part numbers
- ✅ Error handling (invalid part)

---

## Performance

| Scenario | Response Time |
|----------|---------------|
| First call (cold start) | 3-5 seconds |
| With AI explanation | 2-3 seconds |
| Without AI explanation | 0.5-1 second |

---

## Project Structure

```
Demand Forecast/
├── data/
│   ├── raw/
│   │   └── master_data_dummy.csv    # Historical data
│   └── processed/                    # Generated during training
│       ├── train_data.csv
│       └── test_data.csv
├── models/                           # Generated during training
│   ├── prophet_model.pkl
│   ├── arima_model.pkl
│   ├── lstm_model.h5
│   ├── xgboost_model.pkl
│   ├── feature_columns.pkl
│   ├── best_model_info.json
│   └── training_results.json
├── plugin.py                         # Main plugin interface
├── forecaster.py                     # Forecasting engine
├── ai_explainer.py                   # AI integration
├── data_processor.py                 # Feature engineering
├── model_trainer.py                  # Model training
├── train_models.py                   # Training script
├── test_plugin.py                    # Test suite
├── requirements.txt                  # Dependencies
├── .env                              # Configuration
└── README.md                         # This file
```

---

## Integration Example

### Python

```python
from plugin import DemandForecastPlugin

# Initialize once
plugin = DemandForecastPlugin()

# Use multiple times
parts = ["PN-125-5506-A", "AN-559-5557", "NAS-132-1488"]

for part in parts:
    result = plugin.process({
        "part_number": part,
        "include_ai_explanation": True
    })
    
    if result["status"] == "success":
        print(f"{part}: {result['forecast_prediction']['predicted_date']}")
```

### REST API (Flask Example)

```python
from flask import Flask, request, jsonify
from plugin import DemandForecastPlugin

app = Flask(__name__)
plugin = DemandForecastPlugin()

@app.route('/forecast', methods=['POST'])
def forecast():
    input_data = request.json
    result = plugin.process(input_data)
    return jsonify(result)

if __name__ == '__main__':
    app.run(port=5000)
```

---

## Error Handling

The plugin returns error responses in this format:

```json
{
  "status": "error",
  "error": "No historical data found for part number: INVALID-123",
  "error_type": "data_not_found",
  "part_number": "INVALID-123"
}
```

**Error Types:**
- `validation_error`: Invalid input format
- `data_not_found`: Part not in historical data
- `processing_error`: Error during forecasting
- `json_parse_error`: Invalid JSON string

---

## Troubleshooting

### Issue: "No trained model found"
**Solution:** Run `python train_models.py` first

### Issue: "Azure OpenAI not configured"
**Solution:** Update `.env` file with your credentials

### Issue: "No historical data found"
**Solution:** Ensure the part number exists in `master_data_dummy.csv`

---

## License

Proprietary - Internal Use Only

---

## Support

For questions or issues, contact the development team.

# AI-Powered Demand Forecast Plugin
## Complete Integration Guide for .NET Backend Teams

**Document Version:** 2.0  
**Last Updated:** February 9, 2026  
**Target Audience:** .NET Backend Developers  
**Plugin Type:** Python-based AI/ML Microservice

---

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [What This Plugin Does (Business Context)](#what-this-plugin-does)
3. [How AI/ML Works in This Application](#how-aiml-works-in-this-application)
4. [Technical Architecture](#technical-architecture)
5. [Data Flow & Computation Pipeline](#data-flow--computation-pipeline)
6. [Integration Methods for .NET](#integration-methods-for-net)
7. [API Reference](#api-reference)
8. [Data Storage & Model Persistence](#data-storage--model-persistence)
9. [Setup & Deployment](#setup--deployment)
10. [Error Handling & Troubleshooting](#error-handling--troubleshooting)
11. [Performance Considerations](#performance-considerations)
12. [Security & Best Practices](#security--best-practices)

---

## Executive Summary

This is an **AI-powered demand forecasting plugin** for airline parts inventory management. It predicts:
- **WHEN** a part will be needed (predicted date)
- **HOW MANY** units will be required (quantity)
- **HOW CONFIDENT** the prediction is (confidence score)
- **WHY** this prediction was made (AI-generated explanation)

**Key Technology Stack:**
- **Language:** Python 3.8+
- **ML Framework:** TensorFlow, XGBoost, Prophet, ARIMA
- **AI Service:** Azure OpenAI GPT-4o
- **API Framework:** Flask (REST API)
- **Data Processing:** Pandas, NumPy, Scikit-learn

**Integration Approach:** This Python service runs as a **microservice** that your .NET application calls via REST API.

---

## What This Plugin Does (Business Context)

### Problem Statement
Airlines need to predict when aircraft parts will fail or need replacement to:
- Avoid costly Aircraft on Ground (AOG) situations
- Optimize inventory levels
- Plan procurement in advance
- Reduce maintenance downtime

### Solution
This plugin analyzes historical data about parts (health metrics, usage patterns, failure rates) and uses machine learning to forecast future demand.

### Input
A simple request with a part number:
```json
{
  "part_number": "PN-125-5506-A",
  "include_ai_explanation": true
}
```

### Output
A comprehensive forecast with actionable insights:
```json
{
  "status": "success",
  "forecast_prediction": {
    "predicted_date": "2026-03-21",
    "days_until_demand": 90,
    "demand_quantity": 4,
    "confidence_score": 77.4
  },
  "ai_explanation": {
    "executive_summary": "This part will need replacement in approximately 90 days...",
    "action_plan": "Order replacement parts within 30 days..."
  }
}
```

---

## How AI/ML Works in This Application

### For .NET Developers New to AI/ML

Think of Machine Learning as **pattern recognition from historical data**. Instead of writing explicit rules, we train models to learn patterns automatically.

#### Traditional Programming vs Machine Learning

**Traditional Approach (Rule-Based):**
```csharp
// You write explicit rules
if (part.RemainingLife < 20% && part.FailureProbability > 5%) 
{
    demandDate = DateTime.Now.AddDays(7);
}
```

**Machine Learning Approach:**
```python
# Model learns patterns from 1000s of examples
model.train(historical_data)  # Training phase
prediction = model.predict(new_part_data)  # Prediction phase
```

### The ML Pipeline in This Application

#### Phase 1: Training (One-Time Setup)
```
Historical Data → Feature Engineering → Model Training → Best Model Selection
```

1. **Historical Data**: 1000+ records of parts with their health metrics, usage, and actual failure dates
2. **Feature Engineering**: Extract 70+ predictive features (explained below)
3. **Model Training**: Train 4 different ML algorithms
4. **Best Model Selection**: Automatically pick the most accurate model

#### Phase 2: Prediction (Runtime)
```
Part Number → Load Part Data → Extract Features → ML Prediction → Business Logic → Final Forecast
```

### The 4 ML Models Explained

#### 1. **Prophet** (Facebook's Time Series Model)
- **What it does**: Finds seasonal patterns (e.g., parts fail more in summer)
- **Best for**: Data with clear seasonal trends
- **How it works**: Decomposes time series into trend + seasonality + holidays

#### 2. **ARIMA** (Statistical Model)
- **What it does**: Uses past values to predict future values
- **Best for**: Short-term forecasts with stable patterns
- **How it works**: AutoRegressive (past values) + Moving Average (past errors)

#### 3. **LSTM** (Deep Learning Neural Network)
- **What it does**: Learns complex non-linear patterns
- **Best for**: Long sequences with complex dependencies
- **How it works**: Recurrent neural network with memory cells

#### 4. **XGBoost** (Gradient Boosting)
- **What it does**: Combines many decision trees for accurate predictions
- **Best for**: Structured data with many features (our current best model)
- **How it works**: Builds trees sequentially, each correcting previous errors

### Feature Engineering (70+ Features)

**What are features?** Features are the "inputs" to the ML model. Think of them as columns in a database table that help predict the target.

**Example Features:**

| Feature Category | Examples | Why It Matters |
|-----------------|----------|----------------|
| **Health Metrics** | RUL (Remaining Useful Life), Health Index, Failure Probability | Direct indicators of part condition |
| **Time Features** | Month, Quarter, Day of Week, Seasonality | Parts fail more in certain seasons |
| **Usage Patterns** | Cycles Remaining, MTBF Hours | High usage = faster degradation |
| **Stock Data** | Current Quantity, Reorder Point | Inventory levels affect demand urgency |
| **Categorical** | Part Criticality (AOG/Critical/Standard) | Critical parts need faster response |
| **Interaction Features** | RUL × Health Index | Combined effects are more predictive |

**Feature Engineering Code Flow:**
```python
# Raw data: "RUL: 5842 hours (77%)"
# Extracted features:
RUL_hours = 5842
RUL_percentage = 77
RUL_Health_interaction = 5842 * 81  # Combined feature
```

### Hybrid Forecasting Logic

This plugin uses **Hybrid AI** = Machine Learning + Physics-based Rules

#### Mode 1: Specific Serial Number (Asset Failure Prediction)
**Question:** When will THIS specific unit fail?

**Logic:**
```
IF RUL ≤ 20%:
    Predict immediate demand (1-7 days)
ELSE:
    Calculate degradation rate from ML model
    Adjust based on failure probability
    Predict failure date
```

#### Mode 2: Fleet-Level (Inventory Replenishment)
**Question:** When do we need to order more parts for the fleet?

**Logic:**
```
Current Stock = 5 units
ML Predicted Consumption = 4 units/month
Daily Usage = 4/30 = 0.133 units/day
Days Until Stockout = 5 / 0.133 = 37 days
```

### AI Explanation (Azure OpenAI Integration)

After the ML model predicts the date, we use **GPT-4o** to generate human-readable explanations.

**How it works:**
1. Take the ML prediction results
2. Create a detailed prompt with all context
3. Send to Azure OpenAI API
4. Parse the response into structured sections

**Why use AI for explanations?**
- Translates technical metrics into business language
- Provides actionable recommendations
- Explains the "why" behind predictions

---

## Technical Architecture

### Component Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    .NET Application                          │
│  ┌────────────────────────────────────────────────────────┐ │
│  │  Your Business Logic (C#)                              │ │
│  │  - Inventory Management                                │ │
│  │  - Procurement Workflows                               │ │
│  │  - Maintenance Scheduling                              │ │
│  └────────────────────────────────────────────────────────┘ │
│                          │                                   │
│                          │ HTTP POST /predict                │
│                          ▼                                   │
└──────────────────────────┼───────────────────────────────────┘
                           │
                           │ JSON Request
                           │
┌──────────────────────────▼───────────────────────────────────┐
│              Python Microservice (Flask)                      │
│  ┌────────────────────────────────────────────────────────┐ │
│  │  app.py (Flask REST API)                               │ │
│  │  - /predict endpoint                                   │ │
│  │  - /health endpoint                                    │ │
│  └────────────────────────────────────────────────────────┘ │
│                          │                                   │
│                          ▼                                   │
│  ┌────────────────────────────────────────────────────────┐ │
│  │  plugin.py (Main Plugin Interface)                     │ │
│  │  - Input validation                                    │ │
│  │  - Orchestration                                       │ │
│  └────────────────────────────────────────────────────────┘ │
│           │                                    │             │
│           ▼                                    ▼             │
│  ┌──────────────────┐              ┌──────────────────────┐ │
│  │  forecaster.py   │              │  ai_explainer.py     │ │
│  │  - Load ML model │              │  - Azure OpenAI     │ │
│  │  - Predict date  │              │  - Generate text    │ │
│  │  - Calculate qty │              │                      │ │
│  └──────────────────┘              └──────────────────────┘ │
│           │                                                  │
│           ▼                                                  │
│  ┌────────────────────────────────────────────────────────┐ │
│  │  data_processor.py (Feature Engineering)               │ │
│  │  - Extract 70+ features                                │ │
│  │  - Transform data                                      │ │
│  └────────────────────────────────────────────────────────┘ │
│           │                                                  │
│           ▼                                                  │
│  ┌────────────────────────────────────────────────────────┐ │
│  │  Trained Models (Disk Storage)                         │ │
│  │  - xgboost_model.pkl                                   │ │
│  │  - feature_columns.pkl                                 │ │
│  │  - best_model_info.json                                │ │
│  └────────────────────────────────────────────────────────┘ │
│           │                                                  │
│           ▼                                                  │
│  ┌────────────────────────────────────────────────────────┐ │
│  │  Historical Data (CSV)                                 │ │
│  │  - master_data_dummy.csv                               │ │
│  └────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────┘
```

### File Structure
```
Demand Forecast/
├── app.py                          # Flask REST API server
├── plugin.py                       # Main plugin interface
├── forecaster.py                   # ML prediction engine
├── ai_explainer.py                 # Azure OpenAI integration
├── data_processor.py               # Feature engineering
├── model_trainer.py                # Model training (offline)
├── train_models.py                 # Training script
├── requirements.txt                # Python dependencies
├── .env                            # Configuration (API keys)
├── data/
│   ├── raw/
│   │   └── master_data_dummy.csv   # Historical data
│   └── processed/                  # Generated during training
│       ├── train_data.csv
│       └── test_data.csv
└── models/                         # Trained ML models
    ├── xgboost_model.pkl           # Best model (binary)
    ├── prophet_model.pkl
    ├── arima_model.pkl
    ├── lstm_model.h5
    ├── feature_columns.pkl         # Feature list
    ├── best_model_info.json        # Model metadata
    └── training_results.json       # Performance metrics
```

---

## Data Flow & Computation Pipeline

### Step-by-Step Request Flow

#### Step 1: .NET Application Sends Request
```csharp
// C# code in your .NET application
var client = new HttpClient();
var request = new 
{
    part_number = "PN-125-5506-A",
    include_ai_explanation = true
};

var response = await client.PostAsJsonAsync(
    "http://python-service:5000/predict", 
    request
);
```

#### Step 2: Flask Receives Request
```python
# app.py
@app.route('/predict', methods=['POST'])
def predict():
    data = request.get_json()  # Parse JSON
    result = plugin.process(data)  # Call plugin
    return jsonify(result)  # Return JSON
```

#### Step 3: Plugin Validates Input
```python
# plugin.py - validate_input()
✓ Check if part_number exists
✓ Check if it's a string
✓ Validate optional fields
✗ Return error if invalid
```

#### Step 4: Forecaster Loads Part History
```python
# forecaster.py - get_part_history()
1. Load master_data_dummy.csv
2. Filter rows WHERE Part Number = "PN-125-5506-A"
3. Sort by timestamp
4. Return historical records
```

**Example Data Retrieved:**
```
Part Number: PN-125-5506-A
Records: 52 rows (weekly data for 1 year)
Latest Record:
  - RUL: 5842 hours (77%)
  - Health Index: 81/100
  - Failure Probability: 2.26%
  - Stock: 5 units
  - Expected Consumption: 4 units/month
```

#### Step 5: Feature Engineering
```python
# data_processor.py - prepare_features()
Raw Data → Extract Features → Transform → 70+ Features

Example Transformations:
  "RUL: 5842 hours (77%)" → RUL_hours=5842, RUL_percentage=77
  "Last Update: 2025-12-20" → month=12, quarter=4, is_peak_season=1
  Quantity=5, Reorder_Point=3 → Stock_Reorder_ratio=1.67
```

**Feature Vector Created:**
```python
[
  5842,      # RUL_hours
  77,        # RUL_percentage
  81,        # Health_Index
  2.26,      # Failure_Probability
  0.15,      # Anomaly_Score
  12500,     # Cost_USD
  95,        # Data_Quality
  5,         # Quantity
  2400,      # Cycles_Remaining
  8000,      # MTBF_Hours
  12,        # month
  4,         # quarter
  ... (60 more features)
]
```

#### Step 6: ML Model Prediction
```python
# forecaster.py - predict_demand_date()
1. Load XGBoost model from disk
2. Pass feature vector to model
3. Model outputs: predicted_consumption = 4.2 units/month

# ML Model Internal Process (simplified):
# XGBoost has 200 decision trees
# Each tree votes on the prediction
# Final prediction = weighted average of all trees
```

#### Step 7: Hybrid Forecasting Logic
```python
# Combine ML prediction with physics-based rules

IF serial_number provided:
    # Asset-specific prediction
    IF RUL_percentage <= 20%:
        days_until_demand = random(1, 7)  # Critical!
    ELSE:
        usage_rate = ml_consumption / historical_avg
        weeks_to_critical = (RUL% - 20%) * cycles / weekly_usage
        days_until_demand = weeks_to_critical * 7
        
        IF failure_probability > 5%:
            days_until_demand *= 0.7  # Accelerate timeline
            
ELSE:
    # Fleet inventory prediction
    current_stock = 5
    daily_usage = ml_consumption / 30 = 4.2 / 30 = 0.14
    safety_stock = ml_consumption * 0.1 = 0.42
    available = max(0, current_stock - safety_stock) = 4.58
    days_until_demand = available / daily_usage = 32 days
```

#### Step 8: Confidence Score Calculation
```python
# Calculate how confident we are in this prediction
confidence = (
    0.25 * data_quality +           # 95% → 23.75
    0.20 * pattern_consistency +    # 85% → 17.00
    0.20 * health_confidence +      # 81% → 16.20
    0.20 * anomaly_confidence +     # 85% → 17.00
    0.15 * rul_confidence           # 77% → 11.55
) = 85.5%

confidence_level = "HIGH"  # ≥80%
```

#### Step 9: AI Explanation Generation
```python
# ai_explainer.py - generate_explanation()
1. Create detailed prompt with all forecast data
2. Call Azure OpenAI API:
   POST https://your-endpoint.openai.azure.com/chat/completions
   {
     "model": "gpt-4o",
     "messages": [
       {"role": "system", "content": "You are an aviation analyst..."},
       {"role": "user", "content": "Analyze this forecast: ..."}
     ]
   }
3. Parse GPT-4o response into sections
4. Return structured explanation
```

#### Step 10: Return Final Result
```python
# Build final JSON response
result = {
    "status": "success",
    "part_information": {...},
    "forecast_prediction": {
        "predicted_date": "2026-01-21",
        "days_until_demand": 32,
        "demand_quantity": 4,
        "confidence_score": 85.5
    },
    "current_status": {...},
    "metadata": {
        "processing_time_ms": 2340
    },
    "ai_explanation": {...}
}
```

### Computation Time Breakdown

| Step | Operation | Time |
|------|-----------|------|
| 1-3 | Request validation | ~10ms |
| 4 | Load part history (CSV read) | ~200ms |
| 5 | Feature engineering | ~300ms |
| 6 | ML model prediction | ~50ms |
| 7-8 | Hybrid logic + confidence | ~20ms |
| 9 | Azure OpenAI API call | ~1500ms |
| 10 | JSON serialization | ~10ms |
| **Total** | **With AI explanation** | **~2100ms** |
| **Total** | **Without AI** | **~600ms** |

---

## Integration Methods for .NET

### Method 1: REST API Integration (Recommended)

This is the **simplest and most common** approach for .NET applications.

#### Architecture
```
.NET App → HTTP POST → Python Flask Service → HTTP Response → .NET App
```

#### Python Service Setup
```bash
# Start the Flask server
python app.py
# Server runs on http://localhost:5000
```

#### C# Integration Code

**Option A: Using HttpClient (Modern .NET)**
```csharp
using System.Net.Http;
using System.Net.Http.Json;
using System.Text.Json;

public class DemandForecastClient
{
    private readonly HttpClient _httpClient;
    private readonly string _baseUrl;
    
    public DemandForecastClient(string baseUrl = "http://localhost:5000")
    {
        _httpClient = new HttpClient();
        _baseUrl = baseUrl;
    }
    
    public async Task<ForecastResult> GetForecastAsync(string partNumber, bool includeAI = true)
    {
        var request = new ForecastRequest
        {
            PartNumber = partNumber,
            IncludeAiExplanation = includeAI
        };
        
        var response = await _httpClient.PostAsJsonAsync(
            $"{_baseUrl}/predict", 
            request
        );
        
        response.EnsureSuccessStatusCode();
        
        var result = await response.Content.ReadFromJsonAsync<ForecastResult>();
        return result;
    }
    
    public async Task<bool> CheckHealthAsync()
    {
        var response = await _httpClient.GetAsync($"{_baseUrl}/health");
        return response.IsSuccessStatusCode;
    }
}

// Request DTO
public class ForecastRequest
{
    [JsonPropertyName("part_number")]
    public string PartNumber { get; set; }
    
    [JsonPropertyName("serial_number")]
    public string SerialNumber { get; set; }
    
    [JsonPropertyName("include_ai_explanation")]
    public bool IncludeAiExplanation { get; set; } = true;
}

// Response DTO
public class ForecastResult
{
    [JsonPropertyName("status")]
    public string Status { get; set; }
    
    [JsonPropertyName("part_information")]
    public PartInformation PartInfo { get; set; }
    
    [JsonPropertyName("forecast_prediction")]
    public ForecastPrediction Prediction { get; set; }
    
    [JsonPropertyName("current_status")]
    public CurrentStatus CurrentStatus { get; set; }
    
    [JsonPropertyName("metadata")]
    public Metadata Metadata { get; set; }
    
    [JsonPropertyName("ai_explanation")]
    public AiExplanation AiExplanation { get; set; }
    
    [JsonPropertyName("error")]
    public string Error { get; set; }
}

public class PartInformation
{
    [JsonPropertyName("part_number")]
    public string PartNumber { get; set; }
    
    [JsonPropertyName("description")]
    public string Description { get; set; }
    
    [JsonPropertyName("ata_chapter")]
    public string AtaChapter { get; set; }
    
    [JsonPropertyName("criticality")]
    public string Criticality { get; set; }
}

public class ForecastPrediction
{
    [JsonPropertyName("predicted_date")]
    public string PredictedDate { get; set; }
    
    [JsonPropertyName("days_until_demand")]
    public int DaysUntilDemand { get; set; }
    
    [JsonPropertyName("date_range")]
    public DateRange DateRange { get; set; }
    
    [JsonPropertyName("demand_quantity")]
    public int DemandQuantity { get; set; }
    
    [JsonPropertyName("confidence_score")]
    public double ConfidenceScore { get; set; }
    
    [JsonPropertyName("confidence_level")]
    public string ConfidenceLevel { get; set; }
}

public class DateRange
{
    [JsonPropertyName("start")]
    public string Start { get; set; }
    
    [JsonPropertyName("end")]
    public string End { get; set; }
}

public class CurrentStatus
{
    [JsonPropertyName("rul_hours")]
    public double RulHours { get; set; }
    
    [JsonPropertyName("rul_percentage")]
    public double RulPercentage { get; set; }
    
    [JsonPropertyName("health_index")]
    public double HealthIndex { get; set; }
    
    [JsonPropertyName("failure_probability")]
    public double FailureProbability { get; set; }
    
    [JsonPropertyName("stock_available")]
    public int StockAvailable { get; set; }
    
    [JsonPropertyName("stock_status")]
    public string StockStatus { get; set; }
}

public class Metadata
{
    [JsonPropertyName("forecast_date")]
    public string ForecastDate { get; set; }
    
    [JsonPropertyName("model_used")]
    public string ModelUsed { get; set; }
    
    [JsonPropertyName("data_points")]
    public int DataPoints { get; set; }
    
    [JsonPropertyName("processing_time_ms")]
    public int ProcessingTimeMs { get; set; }
}

public class AiExplanation
{
    [JsonPropertyName("executive_summary")]
    public string ExecutiveSummary { get; set; }
    
    [JsonPropertyName("detailed_analysis")]
    public string DetailedAnalysis { get; set; }
    
    [JsonPropertyName("action_plan")]
    public string ActionPlan { get; set; }
    
    [JsonPropertyName("risk_assessment")]
    public string RiskAssessment { get; set; }
}
```

**Usage Example:**
```csharp
// In your service or controller
var forecastClient = new DemandForecastClient("http://python-service:5000");

try
{
    var result = await forecastClient.GetForecastAsync("PN-125-5506-A");
    
    if (result.Status == "success")
    {
        Console.WriteLine($"Predicted Date: {result.Prediction.PredictedDate}");
        Console.WriteLine($"Quantity: {result.Prediction.DemandQuantity}");
        Console.WriteLine($"Confidence: {result.Prediction.ConfidenceScore}%");
        
        // Use in your business logic
        await CreateProcurementOrder(
            result.PartInfo.PartNumber,
            result.Prediction.DemandQuantity,
            DateTime.Parse(result.Prediction.PredictedDate)
        );
    }
    else
    {
        Console.WriteLine($"Error: {result.Error}");
    }
}
catch (HttpRequestException ex)
{
    Console.WriteLine($"Service unavailable: {ex.Message}");
}
```

**Option B: Using RestSharp (Alternative)**
```csharp
using RestSharp;

var client = new RestClient("http://localhost:5000");
var request = new RestRequest("/predict", Method.Post);
request.AddJsonBody(new 
{ 
    part_number = "PN-125-5506-A",
    include_ai_explanation = true 
});

var response = await client.ExecuteAsync<ForecastResult>(request);
if (response.IsSuccessful)
{
    var forecast = response.Data;
    // Use forecast data
}
```

### Method 2: Process Interop (Direct Python Execution)

For scenarios where you want to run Python directly from .NET without a separate service.

#### C# Code
```csharp
using System.Diagnostics;

public class PythonPluginExecutor
{
    private readonly string _pythonPath;
    private readonly string _scriptPath;
    
    public PythonPluginExecutor(string pythonPath, string scriptPath)
    {
        _pythonPath = pythonPath;  // e.g., "C:\\Python39\\python.exe"
        _scriptPath = scriptPath;   // e.g., "C:\\DemandForecast\\plugin_cli.py"
    }
    
    public async Task<string> ExecuteForecastAsync(string partNumber)
    {
        var startInfo = new ProcessStartInfo
        {
            FileName = _pythonPath,
            Arguments = $"\"{_scriptPath}\" \"{partNumber}\"",
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            UseShellExecute = false,
            CreateNoWindow = true
        };
        
        using var process = new Process { StartInfo = startInfo };
        process.Start();
        
        string output = await process.StandardOutput.ReadToEndAsync();
        string error = await process.StandardError.ReadToEndAsync();
        
        await process.WaitForExitAsync();
        
        if (process.ExitCode != 0)
        {
            throw new Exception($"Python error: {error}");
        }
        
        return output;  // JSON string
    }
}
```

**Pros:** No separate service to manage  
**Cons:** Slower (process startup overhead), harder to scale

### Method 3: Python.NET (Embedded Python)

For advanced scenarios where you want to embed Python in .NET.

```csharp
using Python.Runtime;

public class EmbeddedPythonForecast
{
    public string GetForecast(string partNumber)
    {
        using (Py.GIL())
        {
            dynamic plugin = Py.Import("plugin");
            dynamic forecaster = plugin.DemandForecastPlugin();
            
            dynamic input_data = new PyDict();
            input_data["part_number"] = partNumber;
            input_data["include_ai_explanation"] = true;
            
            dynamic result = forecaster.process(input_data);
            
            return result.ToString();
        }
    }
}
```

**Pros:** Direct integration, no HTTP overhead  
**Cons:** Complex setup, version compatibility issues

---

## API Reference

### Endpoint: POST /predict

**URL:** `http://<host>:<port>/predict`

**Method:** `POST`

**Content-Type:** `application/json`

#### Request Body

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `part_number` | string | ✅ Yes | - | Part number from master data |
| `serial_number` | string | ❌ No | null | Specific serial number for asset-level prediction |
| `include_ai_explanation` | boolean | ❌ No | true | Include GPT-4o explanation (adds ~1.5s) |

**Example Request:**
```json
{
  "part_number": "PN-125-5506-A",
  "serial_number": "SN-394846763",
  "include_ai_explanation": true
}
```

#### Success Response (200 OK)

```json
{
  "status": "success",
  "part_information": {
    "part_number": "PN-125-5506-A",
    "description": "Hydraulic Pump Assembly",
    "ata_chapter": "29",
    "criticality": "Critical"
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
    "forecast_date": "2026-02-09 11:30:45",
    "model_used": "XGBOOST (Hybrid)",
    "data_points": 52,
    "processing_time_ms": 2340
  },
  "ai_explanation": {
    "executive_summary": "Based on current health metrics and usage patterns, this hydraulic pump will require replacement in approximately 90 days. The prediction confidence is medium (77%) due to stable historical consumption patterns.",
    "detailed_analysis": "The forecast is driven by three key factors: (1) Remaining Useful Life at 77% indicates moderate wear, (2) Health Index of 81/100 shows good condition but declining, (3) Historical consumption averaging 4 units/month. The ML model (XGBoost) analyzed 52 weeks of data and identified seasonal patterns in usage.",
    "action_plan": "- **Immediate (Within 7 days)**: Review current stock levels and verify 5 units are available\n- **Short-term (30 days)**: Initiate procurement process for 4 units to ensure delivery before predicted demand date\n- **Mid-term (60 days)**: Schedule preventive maintenance inspection\n- **Monitoring**: Track RUL weekly; if it drops below 50%, expedite procurement",
    "risk_assessment": "Failure to act on this forecast could result in stockout during peak season (Q2), potentially causing 2-3 days of aircraft downtime. Given the part's 'Critical' classification, this would impact flight operations and revenue."
  }
}
```

#### Error Response (400 Bad Request)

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
- `json_parse_error`: Invalid JSON

### Endpoint: GET /health

**URL:** `http://<host>:<port>/health`

**Method:** `GET`

**Response:**
```json
{
  "status": "healthy",
  "service": "demand-forecast-plugin"
}
```

---

## Data Storage & Model Persistence

### Historical Data Storage

**File:** `data/raw/master_data_dummy.csv`

**Format:** CSV (Comma-Separated Values)

**Size:** ~1.5 MB (1,248 rows × 35 columns)

**Schema:**
```
Part Number (OEM), Serial Number, Description, ATA Chapter, 
Part Criticality, RUL, Health Index, Failure Probability, 
Anomaly Score, Expected Consumption, Quantity, Stock Status,
Cycles Remaining, MTBF Hours, Min Stock, Max Stock, 
Reorder Point, Reorder Quantity, Cost (USD), 
Maintenance Type, Condition, Ownership Type, Site,
Last Overhaul Date, Next Maintenance Due, 
Data Quality Score, Last Update (Timestamp), ...
```

**Sample Row:**
```csv
PN-125-5506-A,SN-394846763,Hydraulic Pump Assembly,29,Critical,
5842 hours (77%),81/100,2.26%,0.15 (Low),4,5,OEM Available,
2400,8000,2,10,3,5,$12500,C,Serviceable,Owned,JFK,
01/15/2024,06/15/2026,95%,2025-12-20 14:30:00,...
```

**How .NET Can Provide Data:**

**Option 1: Replace CSV with Database Query**
Modify `forecaster.py` to query your SQL Server:
```python
import pyodbc

def load_data(self):
    conn = pyodbc.connect('DRIVER={SQL Server};SERVER=...;DATABASE=...;')
    query = "SELECT * FROM PartsMasterData"
    self.df = pd.read_sql(query, conn)
```

**Option 2: API Endpoint for Data**
Create a .NET API that Python calls:
```python
import requests

def load_data(self):
    response = requests.get('http://dotnet-api/api/parts/history')
    data = response.json()
    self.df = pd.DataFrame(data)
```

**Option 3: Scheduled CSV Export**
Your .NET app exports CSV daily:
```csharp
var parts = await _dbContext.Parts.ToListAsync();
var csv = ToCsv(parts);
File.WriteAllText("master_data_dummy.csv", csv);
```

### Model Storage

**Location:** `models/` directory

**Files:**
1. **xgboost_model.pkl** (2.3 MB) - Trained XGBoost model (binary pickle)
2. **prophet_model.pkl** (1.8 MB) - Prophet model
3. **arima_model.pkl** (0.5 MB) - ARIMA model
4. **lstm_model.h5** (3.1 MB) - LSTM neural network (HDF5 format)
5. **feature_columns.pkl** (10 KB) - List of 70+ feature names
6. **best_model_info.json** (1 KB) - Metadata about best model
7. **training_results.json** (2 KB) - Performance metrics

**Persistence Strategy:**
- Models are loaded **once** when Flask starts (singleton pattern)
- Kept in memory for fast predictions
- No database needed for models

**Model Retraining:**
```bash
# Run this monthly or when new data is available
python train_models.py
# This will:
# 1. Load latest historical data
# 2. Retrain all 4 models
# 3. Select best model
# 4. Save to models/ directory
# 5. Flask auto-reloads (if configured)
```

**Version Control for Models:**
```
models/
├── v1.0/
│   ├── xgboost_model.pkl
│   └── best_model_info.json
├── v1.1/
│   ├── xgboost_model.pkl
│   └── best_model_info.json
└── current/  (symlink to latest)
```

### Configuration Storage

**File:** `.env`

**Format:** Key-Value pairs

**Contents:**
```env
# Azure OpenAI Configuration
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_KEY=your-api-key-here
AZURE_OPENAI_DEPLOYMENT=gpt-4o

# Optional: Database connection (if you add SQL support)
# DB_CONNECTION_STRING=Server=...;Database=...;
```

**Security Note:** Never commit `.env` to source control. Use Azure Key Vault or similar for production.

---

## Setup & Deployment

### Prerequisites

1. **Python 3.8+** installed
2. **pip** (Python package manager)
3. **Azure OpenAI** account with GPT-4o deployment

### Step 1: Install Python Dependencies

```bash
cd "C:\Path\To\Demand Forecast"
pip install -r requirements.txt
```

**Dependencies Installed:**
- pandas, numpy (data processing)
- scikit-learn (ML utilities)
- prophet, statsmodels (time series models)
- tensorflow (deep learning)
- xgboost (gradient boosting)
- openai (Azure OpenAI SDK)
- flask (web framework)
- python-dotenv (config management)

### Step 2: Configure Azure OpenAI

Edit `.env` file:
```env
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_KEY=abc123...
AZURE_OPENAI_DEPLOYMENT=gpt-4o
```

### Step 3: Train Models (One-Time)

```bash
python train_models.py
```

**Expected Output:**
```
================================================================================
FEATURE ENGINEERING PIPELINE
================================================================================
Loading data...
✓ Loaded 1,248 rows, 35 columns
Extracting numeric features...
✓ Extracted 7 numeric features
Creating time-based features...
✓ Created 18 time-based features
Encoding categorical features...
✓ Encoded categorical features
Creating interaction features...
✓ Created 6 interaction features
Handling missing values...
✓ Handled missing values
Selecting features for modeling...
✓ Selected 72 features for modeling
✓ Training set: 998 samples
✓ Test set: 250 samples

================================================================================
MODEL TRAINING PIPELINE
================================================================================
Training Prophet model...
✓ Prophet trained - RMSE: 1.234
Training ARIMA model...
✓ ARIMA trained - RMSE: 1.456
Training LSTM model...
✓ LSTM trained - RMSE: 1.189
Training XGBoost model...
✓ XGBoost trained - RMSE: 0.987

================================================================================
MODEL TRAINING COMPLETE!
================================================================================
Best Model: XGBoost
RMSE: 0.987
MAE: 0.756
All models saved to: ./models/
```

**Time Required:** 5-10 minutes

### Step 4: Start Flask Service

```bash
python app.py
```

**Output:**
```
Initializing Demand Forecast Microservice...
================================================================================
DEMAND FORECAST PLUGIN
================================================================================
✓ Loaded XGBOOST model
✓ Azure OpenAI initialized (Deployment: gpt-4o)
================================================================================
✓ Plugin initialized and ready
================================================================================
 * Running on http://0.0.0.0:5000
```

### Step 5: Test the Service

**Option A: Using curl**
```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d "{\"part_number\":\"PN-125-5506-A\",\"include_ai_explanation\":true}"
```

**Option B: Using Postman**
1. Create POST request to `http://localhost:5000/predict`
2. Set Body to raw JSON
3. Paste request JSON
4. Send

**Option C: Using C# (see Integration section)**

### Deployment Options

#### Option 1: Docker Container (Recommended for Production)

**Dockerfile:**
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["python", "app.py"]
```

**Build & Run:**
```bash
docker build -t demand-forecast-plugin .
docker run -p 5000:5000 --env-file .env demand-forecast-plugin
```

#### Option 2: Windows Service

Use **NSSM** (Non-Sucking Service Manager):
```bash
nssm install DemandForecast "C:\Python39\python.exe" "C:\DemandForecast\app.py"
nssm start DemandForecast
```

#### Option 3: IIS with Python (Advanced)

Use **HttpPlatformHandler** to host Python in IIS.

#### Option 4: Azure App Service

Deploy as a Python web app to Azure.

---

## Error Handling & Troubleshooting

### Common Errors

#### Error 1: "No trained model found"
**Cause:** Models not trained yet  
**Solution:**
```bash
python train_models.py
```

#### Error 2: "Azure OpenAI not configured"
**Cause:** Missing or invalid .env file  
**Solution:**
1. Check `.env` file exists
2. Verify API key is correct
3. Test with:
```bash
curl https://your-endpoint.openai.azure.com/openai/deployments/gpt-4o/chat/completions \
  -H "api-key: YOUR_KEY"
```

#### Error 3: "No historical data found for part number: XYZ"
**Cause:** Part not in master_data_dummy.csv  
**Solution:**
1. Check CSV for part number
2. Ensure exact match (case-sensitive)
3. Add part to CSV if missing

#### Error 4: "Module not found: prophet"
**Cause:** Dependencies not installed  
**Solution:**
```bash
pip install -r requirements.txt
```

#### Error 5: Connection Refused (from .NET)
**Cause:** Flask service not running  
**Solution:**
1. Check if Python process is running
2. Verify port 5000 is not blocked
3. Test health endpoint:
```bash
curl http://localhost:5000/health
```

### Logging

**Enable Debug Logging:**
```python
# app.py
import logging
logging.basicConfig(level=logging.DEBUG)
```

**Log Files:**
```python
# Add to app.py
import logging
logging.basicConfig(
    filename='forecast.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
```

### Monitoring

**Health Check from .NET:**
```csharp
public async Task<bool> IsServiceHealthy()
{
    try
    {
        var response = await _httpClient.GetAsync($"{_baseUrl}/health");
        return response.IsSuccessStatusCode;
    }
    catch
    {
        return false;
    }
}

// Use in a background service
while (true)
{
    if (!await IsServiceHealthy())
    {
        _logger.LogError("Forecast service is down!");
        // Send alert
    }
    await Task.Delay(TimeSpan.FromMinutes(5));
}
```

---

## Performance Considerations

### Response Times

| Scenario | Time | Optimization |
|----------|------|--------------|
| First call (cold start) | 3-5s | Pre-load models at startup |
| With AI explanation | 2-3s | Cache common forecasts |
| Without AI explanation | 0.5-1s | Default for high-volume |
| Batch predictions (10 parts) | 5-8s | Implement batch endpoint |

### Scaling Strategies

#### 1. Horizontal Scaling
Run multiple Flask instances behind a load balancer:
```
.NET App → Load Balancer → [Flask 1, Flask 2, Flask 3]
```

#### 2. Caching
Cache predictions for frequently requested parts:
```csharp
// In .NET
private readonly IMemoryCache _cache;

public async Task<ForecastResult> GetForecastWithCache(string partNumber)
{
    var cacheKey = $"forecast_{partNumber}";
    
    if (_cache.TryGetValue(cacheKey, out ForecastResult cached))
    {
        return cached;
    }
    
    var result = await _forecastClient.GetForecastAsync(partNumber);
    
    _cache.Set(cacheKey, result, TimeSpan.FromHours(24));
    
    return result;
}
```

#### 3. Async Processing
For non-urgent forecasts, use a queue:
```csharp
// .NET: Add to queue
await _queueService.EnqueueForecastRequest(partNumber);

// Background worker: Process queue
var request = await _queueService.DequeueAsync();
var result = await _forecastClient.GetForecastAsync(request.PartNumber);
await _dbContext.SaveForecastAsync(result);
```

#### 4. Disable AI for Bulk Operations
```csharp
// For batch processing, skip AI explanations
var results = new List<ForecastResult>();
foreach (var part in parts)
{
    var result = await _forecastClient.GetForecastAsync(
        part, 
        includeAI: false  // 3x faster
    );
    results.Add(result);
}
```

### Resource Usage

**Memory:**
- Models in memory: ~10 MB
- Per request: ~5 MB
- Recommended: 512 MB minimum, 2 GB for production

**CPU:**
- Model prediction: Low (optimized C++ libraries)
- Feature engineering: Medium
- Recommended: 2+ cores for production

**Network:**
- Azure OpenAI API: ~2 KB request, ~5 KB response
- Ensure stable internet connection

---

## Security & Best Practices

### 1. API Key Management

**❌ Don't:**
```csharp
var apiKey = "abc123...";  // Hardcoded
```

**✅ Do:**
```csharp
var apiKey = _configuration["AzureOpenAI:ApiKey"];  // From appsettings
// Or use Azure Key Vault
var apiKey = await _keyVaultClient.GetSecretAsync("OpenAI-Key");
```

### 2. Input Validation

**In .NET (before calling Python):**
```csharp
public async Task<ForecastResult> GetForecastAsync(string partNumber)
{
    if (string.IsNullOrWhiteSpace(partNumber))
        throw new ArgumentException("Part number required");
    
    if (!Regex.IsMatch(partNumber, @"^[A-Z]{2,3}-\d{3}-\d{4}(-[A-Z])?$"))
        throw new ArgumentException("Invalid part number format");
    
    // Call Python service
}
```

### 3. Rate Limiting

**Protect Python service from overload:**
```csharp
// In .NET
private readonly SemaphoreSlim _rateLimiter = new SemaphoreSlim(10);  // Max 10 concurrent

public async Task<ForecastResult> GetForecastAsync(string partNumber)
{
    await _rateLimiter.WaitAsync();
    try
    {
        return await _httpClient.PostAsJsonAsync(...);
    }
    finally
    {
        _rateLimiter.Release();
    }
}
```

### 4. Timeout Handling

```csharp
_httpClient.Timeout = TimeSpan.FromSeconds(30);

try
{
    var result = await _httpClient.PostAsJsonAsync(...);
}
catch (TaskCanceledException)
{
    _logger.LogWarning("Forecast request timed out");
    // Return cached result or default
}
```

### 5. HTTPS in Production

**Flask with HTTPS:**
```python
# app.py
if __name__ == '__main__':
    app.run(
        host='0.0.0.0', 
        port=5000,
        ssl_context=('cert.pem', 'key.pem')  # SSL certificate
    )
```

**Or use reverse proxy (Nginx, IIS):**
```
HTTPS → Nginx → HTTP → Flask
```

### 6. Authentication

**Add API key authentication:**
```python
# app.py
@app.before_request
def check_api_key():
    api_key = request.headers.get('X-API-Key')
    if api_key != os.getenv('API_KEY'):
        return jsonify({"error": "Unauthorized"}), 401
```

```csharp
// .NET
_httpClient.DefaultRequestHeaders.Add("X-API-Key", "your-secret-key");
```

---

## Appendix: Sample Data

### Input Examples

**Example 1: Basic Forecast**
```json
{
  "part_number": "PN-125-5506-A"
}
```

**Example 2: Asset-Specific**
```json
{
  "part_number": "PN-125-5506-A",
  "serial_number": "SN-394846763"
}
```

**Example 3: Fast Mode**
```json
{
  "part_number": "AN-559-5557",
  "include_ai_explanation": false
}
```

### Output Examples

See full examples in test output files:
- `test_output_1.json` - Success with AI
- `test_output_2.json` - Success without AI
- `test_output_5.json` - Error case

---

## Support & Contact

For questions or issues:
1. Check this documentation
2. Review error logs
3. Test with sample data
4. Contact AI/ML team

**Key Files to Share with Backend Team:**
- ✅ This document (BACKEND_INTEGRATION_GUIDE.md)
- ✅ Sample C# integration code (above)
- ✅ API request/response examples
- ✅ Test output JSON files

---

**End of Document**

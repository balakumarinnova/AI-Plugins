# AI Demand Forecast Plugin - .NET Integration Quick Start

This guide provides the essential information for integrating the AI Demand Forecast Plugin into a .NET application.

## 1. Prerequisites

Ensure the following Python packages are installed:
```bash
pip install -r requirements.txt
```

## 2. Running the Service

Start the Flask microservice:
```bash
python app.py
```
*The service will start on `http://localhost:5000`*

## 3. JSON Input Format

### Scenario A: Standard Inventory Forecast
Used for general demand planning.
```json
{
  "part_number": "PN-12345",
  "include_ai_explanation": true
}
```

### Scenario B: Specific Asset RUL Prediction
Used when predicting failure for a specific serialized unit.
```json
{
  "part_number": "PN-12345",
  "serial_number": "SN-998877",
  "include_ai_explanation": true
}
```

## 4. JSON Output Format

```json
{
  "status": "success",
  "part_information": {
    "part_number": "PN-12345",
    "description": "Part Description...",
    "criticality": "Critical"
  },
  "forecast_prediction": {
    "predicted_date": "2026-03-15",
    "days_until_demand": 45,
    "demand_quantity": 5,
    "confidence_score": 85.5,
    "confidence_level": "HIGH"
  },
  "ai_explanation": {
    "executive_summary": "High confidence prediction based on usage trends.",
    "detailed_analysis": "...",
    "action_plan": "Order replacements by Q1.",
    "risk_assessment": "Low risk of immediate failure."
  }
}
```

## 5. C# Integration Code (.NET 6+)

Use `HttpClient` to call the service.

```csharp
using System.Text;
using System.Text.Json;

public class DemandForecastService
{
    private readonly HttpClient _httpClient;
    private const string BaseUrl = "http://localhost:5000/predict";

    public DemandForecastService(HttpClient httpClient)
    {
        _httpClient = httpClient;
    }

    public async Task<string> GetForecastAsync(string partNumber, string serialNumber = null)
    {
        var requestData = new
        {
            part_number = partNumber,
            serial_number = serialNumber,
            include_ai_explanation = true
        };

        var json = JsonSerializer.Serialize(requestData);
        var content = new StringContent(json, Encoding.UTF8, "application/json");

        try 
        {
            var response = await _httpClient.PostAsync(BaseUrl, content);
            response.EnsureSuccessStatusCode();
            return await response.Content.ReadAsStringAsync();
        }
        catch (Exception ex)
        {
            // Handle connection errors
            return JsonSerializer.Serialize(new { status = "error", error = ex.Message });
        }
    }
}
```

## 6. Verification
To verify the service is running, you can also check the health endpoint:
- **GET** `http://localhost:5000/health`
- **Response**: `{"status": "healthy", "service": "demand-forecast-plugin"}`

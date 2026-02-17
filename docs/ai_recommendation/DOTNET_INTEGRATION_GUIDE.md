# .NET Integration Guide - AI Recommendation Plugin

## 📋 Table of Contents
1. [Overview](#overview)
2. [Prerequisites](#prerequisites)
3. [Quick Start](#quick-start)
4. [Input Format](#input-format)
5. [Output Format](#output-format)
6. [Integration Approaches](#integration-approaches)
7. [Configuration](#configuration)
8. [Error Handling](#error-handling)
9. [Testing](#testing)
10. [Troubleshooting](#troubleshooting)

---

## Overview

The **AI Recommendation Plugin** is a Python-based service that generates intelligent recommendations for airline inventory anomalies using Large Language Models (LLMs). This guide shows you how to integrate it into your .NET application.

**Key Features:**
- AI-powered analysis of inventory anomalies
- Comprehensive recommendations with cost, time, and distance estimates
- Support for alias parts and alternative parts
- JSON input/output for easy integration
- 40-50% faster than previous version

---

## Prerequisites

### Python Environment
- **Python 3.8 or higher** installed on the server
- Python must be accessible from command line (`python --version`)

### Python Dependencies
Install using the provided `requirements.txt`:

```bash
pip install -r requirements.txt
```

Dependencies:
- `flask>=2.3.0` - Web framework for REST API
- `openai>=1.0.0` - Azure OpenAI integration
- `google-generativeai>=0.3.0` - Google Gemini integration
- `python-dotenv>=1.0.0` - Environment variable management

### LLM API Access
You need **one** of the following:
- **Azure OpenAI** API key and endpoint
- **Google Gemini** API key

---

## Quick Start

### 1. Test the Plugin (Python)

First, verify the plugin works:

```bash
# Navigate to the plugin directory
cd "AI Recommendation"

# Run the test script
python test_new_plugin.py
```

Expected output:
```
✓ Input validation successful
✓ Recommendations generated in 12.3s
✓ Output saved to new_plugin_output.json
```

### 2. Configure Environment Variables

Create a `.env` file in the plugin directory:

```env
# LLM Provider Configuration
LLM_PROVIDER=azure_openai
LLM_API_KEY=your-api-key-here
LLM_ENDPOINT=https://your-endpoint.openai.azure.com/
LLM_MODEL=gpt-4
LLM_TEMPERATURE=0.3

# Optional: Caching
ENABLE_CACHING=true
CACHE_TTL=86400
```

---

## Input Format

The plugin accepts a **JSON array** containing anomaly objects. Even for a single anomaly, wrap it in an array.

### Minimal Example

```json
[
  {
    "anomaly_id": "ANO-2401",
    "part_no": "PN-88231",
    "type": "Missing At Airline",
    "severity": "Critical",
    "description": "Radar Altimeter expected at Dallas DFW, not found in physical inventory",
    "location": "Dallas DFW",
    "sla_remaining": "2h 45m",
    "forecast_7_day_qty": 2,
    "forecast_30_day_qty": 8,
    "current_stock_available": 0,
    "alternative_parts": ["PN-88232"],
    "alias_parts": ["PN-88231-A", "PN-88231-B"],
    "anomaly_details": {
      "part_no": "PN-88231",
      "description": "Radar Altimeter",
      "owner": "Partner Airline",
      "expected_location": "Dallas DFW",
      "current_location": "Unknown",
      "network_impact": "AOG - Aircraft on Ground"
    },
    "alternative_parts_data": [],
    "alias_parts_data": []
  }
]
```

### Field Descriptions

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `anomaly_id` | string | Yes | Unique identifier for the anomaly |
| `part_no` | string | Yes | Primary part number |
| `type` | string | Yes | One of: "Missing At Airline", "Missing At Partner", "Misplaced", "Excess at OEM / Pool" |
| `severity` | string | Yes | One of: "Critical", "High", "Medium", "Low" |
| `description` | string | Yes | Description of the anomaly |
| `location` | string | Yes | Location where anomaly was detected |
| `sla_remaining` | string | Yes | Time remaining to resolve (e.g., "2h 45m") |
| `forecast_7_day_qty` | integer | Yes | Forecasted demand for next 7 days |
| `forecast_30_day_qty` | integer | Yes | Forecasted demand for next 30 days |
| `current_stock_available` | integer | Yes | Current stock available |
| `alternative_parts` | array | Yes | List of alternative part numbers |
| `alias_parts` | array | Yes | List of alias part numbers (same physical part) |
| `anomaly_details` | object | Yes | Type-specific details |
| `alternative_parts_data` | array | Yes | Full data for alternative parts |
| `alias_parts_data` | array | Yes | Full data for alias parts |

**See `input_format_final.json` for a complete example with all fields.**

---

## Output Format

The plugin returns a JSON object with comprehensive recommendations.

### Example Output Structure

```json
{
  "anomaly_id": "ANO-2401",
  "generated_at": "2026-01-20T13:54:00Z",
  "processing_time_seconds": 12.3,
  "immediate_actions": [
    {
      "action": "Transfer PN-88231-B from Houston IAH to Dallas DFW",
      "reason": "Alias part is closest available unit",
      "urgency": "Critical",
      "estimated_time": "1-2 hours",
      "estimated_cost": "$500",
      "estimated_distance": "239 miles",
      "sla_impact": "Resolution within SLA"
    }
  ],
  "primary_recommendation": {
    "option": "Use alias part PN-88231-B from Houston IAH",
    "part_type": "alias",
    "part_no_used": "PN-88231-B",
    "estimated_distance": "239 miles",
    "estimated_time_to_resolution": "1-2 hours",
    "cost_breakdown": {
      "logistics_cost": "$500",
      "handling_fees": "$50",
      "total_cost": "$770"
    },
    "total_financial_impact": "$26,540",
    "sla_feasible": "Yes"
  },
  "alternatives": [...],
  "physical_search_locations": [...],
  "feasibility_analysis": {...},
  "network_insights": {...},
  "risk_mitigation": {...}
}
```

**See `new_plugin_output.json` for a complete example.**

---

## Integration Approaches

### Approach 1: REST API (Recommended) ⭐

Run the plugin as a Flask microservice and call it via HTTP from your .NET application.

#### Step 1: Create Flask API Server

Create `api_server.py`:

```python
from flask import Flask, request, jsonify
from ai_recommendation_plugin import RecommendationPlugin
import logging

app = Flask(__name__)
plugin = RecommendationPlugin()

logging.basicConfig(level=logging.INFO)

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
    app.run(host='0.0.0.0', port=5000, debug=False)
```

#### Step 2: Run the Flask Server

```bash
python api_server.py
```

The API will be available at `http://localhost:5000`

#### Step 3: Call from .NET

```csharp
using System;
using System.Net.Http;
using System.Text;
using System.Text.Json;
using System.Threading.Tasks;

public class AiRecommendationClient
{
    private readonly HttpClient _httpClient;
    private readonly string _baseUrl;

    public AiRecommendationClient(string baseUrl = "http://localhost:5000")
    {
        _httpClient = new HttpClient();
        _baseUrl = baseUrl;
    }

    public async Task<JsonDocument> GetRecommendationsAsync(object anomalyData)
    {
        try
        {
            // Serialize input to JSON
            var jsonContent = JsonSerializer.Serialize(anomalyData);
            var content = new StringContent(jsonContent, Encoding.UTF8, "application/json");

            // Call the API
            var response = await _httpClient.PostAsync(
                $"{_baseUrl}/api/recommendations", 
                content
            );

            // Check response
            response.EnsureSuccessStatusCode();

            // Parse response
            var responseJson = await response.Content.ReadAsStringAsync();
            return JsonDocument.Parse(responseJson);
        }
        catch (HttpRequestException ex)
        {
            Console.WriteLine($"HTTP Error: {ex.Message}");
            throw;
        }
        catch (Exception ex)
        {
            Console.WriteLine($"Error: {ex.Message}");
            throw;
        }
    }

    public async Task<bool> HealthCheckAsync()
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
}

// Usage Example
public class Program
{
    public static async Task Main(string[] args)
    {
        var client = new AiRecommendationClient("http://localhost:5000");

        // Check health
        var isHealthy = await client.HealthCheckAsync();
        Console.WriteLine($"API Health: {isHealthy}");

        // Prepare input data (as array)
        var anomalyData = new[]
        {
            new
            {
                anomaly_id = "ANO-2401",
                part_no = "PN-88231",
                type = "Missing At Airline",
                severity = "Critical",
                description = "Radar Altimeter expected at Dallas DFW",
                location = "Dallas DFW",
                sla_remaining = "2h 45m",
                forecast_7_day_qty = 2,
                forecast_30_day_qty = 8,
                current_stock_available = 0,
                alternative_parts = new[] { "PN-88232" },
                alias_parts = new[] { "PN-88231-A", "PN-88231-B" },
                anomaly_details = new
                {
                    part_no = "PN-88231",
                    description = "Radar Altimeter",
                    owner = "Partner Airline",
                    expected_location = "Dallas DFW",
                    current_location = "Unknown",
                    network_impact = "AOG - Aircraft on Ground"
                },
                alternative_parts_data = new object[] { },
                alias_parts_data = new object[] { }
            }
        };

        // Get recommendations
        var recommendations = await client.GetRecommendationsAsync(anomalyData);
        
        // Access results
        var root = recommendations.RootElement;
        Console.WriteLine($"Anomaly ID: {root.GetProperty("anomaly_id").GetString()}");
        Console.WriteLine($"Generated At: {root.GetProperty("generated_at").GetString()}");
        
        // Access primary recommendation
        var primary = root.GetProperty("primary_recommendation");
        Console.WriteLine($"Primary Option: {primary.GetProperty("option").GetString()}");
        Console.WriteLine($"Estimated Time: {primary.GetProperty("estimated_time_to_resolution").GetString()}");
    }
}
```

**Advantages:**
- ✅ Clean separation of concerns
- ✅ Easy to scale and deploy
- ✅ Language-agnostic (can be called from any language)
- ✅ Can be hosted on a separate server

---

### Approach 2: Process Interop (Subprocess)

Call the Python plugin directly as a subprocess from .NET.

#### Step 1: Create Python Wrapper Script

Create `get_recommendations.py`:

```python
import sys
import json
from ai_recommendation_plugin import RecommendationPlugin

def main():
    try:
        # Read input from stdin
        input_json = sys.stdin.read()
        input_data = json.loads(input_json)
        
        # Get recommendations
        plugin = RecommendationPlugin()
        recommendations = plugin.get_recommendations(input_data=input_data)
        
        # Output to stdout
        print(json.dumps(recommendations, indent=2))
        sys.exit(0)
        
    except Exception as e:
        error_response = {"error": str(e)}
        print(json.dumps(error_response), file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
```

#### Step 2: Call from .NET

```csharp
using System;
using System.Diagnostics;
using System.Text;
using System.Text.Json;
using System.Threading.Tasks;

public class AiRecommendationService
{
    private readonly string _pythonPath;
    private readonly string _scriptPath;

    public AiRecommendationService(
        string pythonPath = "python",
        string scriptPath = @"C:\path\to\get_recommendations.py"
    )
    {
        _pythonPath = pythonPath;
        _scriptPath = scriptPath;
    }

    public async Task<JsonDocument> GetRecommendationsAsync(object anomalyData)
    {
        try
        {
            // Serialize input
            var inputJson = JsonSerializer.Serialize(anomalyData);

            // Configure process
            var processInfo = new ProcessStartInfo
            {
                FileName = _pythonPath,
                Arguments = $"\"{_scriptPath}\"",
                RedirectStandardInput = true,
                RedirectStandardOutput = true,
                RedirectStandardError = true,
                UseShellExecute = false,
                CreateNoWindow = true
            };

            using var process = new Process { StartInfo = processInfo };
            
            // Start process
            process.Start();

            // Write input to stdin
            await process.StandardInput.WriteAsync(inputJson);
            process.StandardInput.Close();

            // Read output
            var output = await process.StandardOutput.ReadToEndAsync();
            var error = await process.StandardError.ReadToEndAsync();

            await process.WaitForExitAsync();

            if (process.ExitCode != 0)
            {
                throw new Exception($"Python process failed: {error}");
            }

            return JsonDocument.Parse(output);
        }
        catch (Exception ex)
        {
            Console.WriteLine($"Error calling Python: {ex.Message}");
            throw;
        }
    }
}

// Usage Example
public class Program
{
    public static async Task Main(string[] args)
    {
        var service = new AiRecommendationService(
            pythonPath: "python",
            scriptPath: @"C:\AI Recommendation\get_recommendations.py"
        );

        // Prepare input (same as REST API example)
        var anomalyData = new[] { /* ... */ };

        // Get recommendations
        var recommendations = await service.GetRecommendationsAsync(anomalyData);
        
        // Process results
        Console.WriteLine(recommendations.RootElement.GetProperty("anomaly_id").GetString());
    }
}
```

**Advantages:**
- ✅ No need for separate server
- ✅ Direct integration
- ✅ Simple deployment

**Disadvantages:**
- ❌ Process overhead for each call
- ❌ Harder to debug
- ❌ No connection pooling

---

### Approach 3: Python.NET (Advanced)

Use Python.NET to call Python code directly from .NET.

#### Step 1: Install Python.NET

```bash
dotnet add package Python.Runtime
```

#### Step 2: .NET Code

```csharp
using Python.Runtime;
using System;
using System.Text.Json;

public class AiRecommendationService
{
    public AiRecommendationService()
    {
        // Initialize Python runtime
        Runtime.PythonDLL = @"C:\Python39\python39.dll"; // Adjust path
        PythonEngine.Initialize();
    }

    public JsonDocument GetRecommendations(object anomalyData)
    {
        using (Py.GIL())
        {
            // Import plugin
            dynamic plugin_module = Py.Import("ai_recommendation_plugin");
            dynamic plugin = plugin_module.RecommendationPlugin();

            // Serialize input to JSON string
            var inputJson = JsonSerializer.Serialize(anomalyData);

            // Call plugin
            dynamic result = plugin.get_recommendations(input_data: inputJson);

            // Convert to .NET
            string resultJson = result.ToString();
            return JsonDocument.Parse(resultJson);
        }
    }

    ~AiRecommendationService()
    {
        PythonEngine.Shutdown();
    }
}
```

**Advantages:**
- ✅ Direct in-process calls
- ✅ Best performance

**Disadvantages:**
- ❌ Complex setup
- ❌ Platform-specific
- ❌ Requires careful memory management

---

## Configuration

### Environment Variables

Create a `.env` file in the plugin directory:

```env
# Required: LLM Provider
LLM_PROVIDER=azure_openai  # or "gemini"

# Required: API Credentials
LLM_API_KEY=your-api-key-here
LLM_ENDPOINT=https://your-endpoint.openai.azure.com/  # For Azure OpenAI only
LLM_MODEL=gpt-4

# Optional: LLM Settings
LLM_TEMPERATURE=0.3

# Optional: Caching
ENABLE_CACHING=true
CACHE_TTL=86400
```

### For Google Gemini

```env
LLM_PROVIDER=gemini
LLM_API_KEY=your-gemini-api-key
LLM_MODEL=gemini-pro
```

---

## Error Handling

### Common Errors

| Error | Cause | Solution |
|-------|-------|----------|
| `ValidationError` | Invalid input format | Check input against `input_format_final.json` |
| `FileNotFoundError` | Missing .env file | Create `.env` with LLM credentials |
| `API Key Error` | Invalid/missing API key | Verify `LLM_API_KEY` in `.env` |
| `Connection Error` | Cannot reach LLM API | Check network and `LLM_ENDPOINT` |
| `JSON Decode Error` | LLM returned invalid JSON | Check LLM configuration and prompt |

### .NET Error Handling Example

```csharp
try
{
    var recommendations = await client.GetRecommendationsAsync(anomalyData);
    // Process recommendations
}
catch (HttpRequestException ex)
{
    // Network error
    Console.WriteLine($"Network error: {ex.Message}");
}
catch (JsonException ex)
{
    // Invalid JSON response
    Console.WriteLine($"Invalid response format: {ex.Message}");
}
catch (Exception ex)
{
    // General error
    Console.WriteLine($"Error: {ex.Message}");
}
```

---

## Testing

### 1. Test Python Plugin Directly

```bash
python test_new_plugin.py
```

### 2. Test REST API

```bash
# Start server
python api_server.py

# In another terminal, test with curl
curl -X POST http://localhost:5000/api/recommendations \
  -H "Content-Type: application/json" \
  -d @input_format_final.json
```

### 3. Test from .NET

Create a unit test:

```csharp
[Test]
public async Task TestRecommendationApi()
{
    var client = new AiRecommendationClient("http://localhost:5000");
    
    // Health check
    var isHealthy = await client.HealthCheckAsync();
    Assert.IsTrue(isHealthy);
    
    // Get recommendations
    var anomalyData = new[] { /* test data */ };
    var result = await client.GetRecommendationsAsync(anomalyData);
    
    Assert.IsNotNull(result);
    Assert.IsTrue(result.RootElement.TryGetProperty("anomaly_id", out _));
}
```

---

## Troubleshooting

### Issue: "Python not found"
**Solution:** Add Python to system PATH or specify full path in .NET code

### Issue: "Module not found: ai_recommendation_plugin"
**Solution:** Ensure you're running from the correct directory or add to PYTHONPATH:
```bash
set PYTHONPATH=C:\path\to\AI Recommendation
```

### Issue: "API returns 500 error"
**Solution:** Check Flask server logs for detailed error messages

### Issue: "Slow performance"
**Solution:** 
- Enable caching in `.env`: `ENABLE_CACHING=true`
- Use REST API approach for connection pooling
- Consider hosting Flask API on a dedicated server

### Issue: "Invalid input format"
**Solution:** Validate your JSON against `input_format_final.json`. Ensure:
- Input is an **array** (even for single anomaly)
- All required fields are present
- Field types match specification

---

## Summary

**Recommended Approach:** REST API (Approach 1)
- Easy to implement
- Scalable
- Language-agnostic
- Production-ready

**Quick Integration Checklist:**
1. ✅ Install Python dependencies: `pip install -r requirements.txt`
2. ✅ Configure `.env` file with LLM credentials
3. ✅ Test plugin: `python test_new_plugin.py`
4. ✅ Create Flask API server (`api_server.py`)
5. ✅ Implement .NET HTTP client
6. ✅ Test end-to-end integration

**Support Files:**
- `input_format_final.json` - Complete input example
- `new_plugin_output.json` - Complete output example
- `final_input_format.md` - Detailed input specification
- `README_V2.md` - Plugin documentation

For questions or issues, contact the AI development team.

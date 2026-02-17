# Backend Team - Quick Reference

## 📦 What You're Getting

A production-ready **AI Recommendation Plugin** (Python) that generates intelligent recommendations for airline inventory anomalies using LLMs.

---

## 🚀 Quick Start (5 Minutes)

### 1. Install Python Dependencies
```bash
cd "AI Recommendation"
pip install -r requirements.txt
```

### 2. Configure API Key
Edit `.env` file:
```env
LLM_PROVIDER=azure_openai
LLM_API_KEY=your-api-key-here
LLM_ENDPOINT=your-endpoint-here
LLM_MODEL=gpt-4
```

### 3. Test It Works
```bash
python test_new_plugin.py
```

Expected output:
```
✓ Input validation successful
✓ Recommendations generated in 12.3s
✓ Output saved to new_plugin_output.json
```

---

## 📖 Integration into .NET

**Read this first:** [`DOTNET_INTEGRATION_GUIDE.md`](DOTNET_INTEGRATION_GUIDE.md)

### Recommended Approach: REST API

**Step 1:** Create `api_server.py` (see integration guide for code)

**Step 2:** Run Flask server
```bash
python api_server.py
```

**Step 3:** Call from C#
```csharp
var client = new AiRecommendationClient("http://localhost:5000");
var recommendations = await client.GetRecommendationsAsync(anomalyData);
```

Complete C# code examples are in the integration guide.

---

## 📥 Input Format

Send a **JSON array** (even for single anomaly):

```json
[
  {
    "anomaly_id": "ANO-2401",
    "part_no": "PN-88231",
    "type": "Missing At Airline",
    "severity": "Critical",
    "description": "Radar Altimeter expected at Dallas DFW",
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

**Full example:** `input_format_final.json`

---

## 📤 Output Format

Returns comprehensive recommendations:

```json
{
  "anomaly_id": "ANO-2401",
  "generated_at": "2026-01-20T13:54:00Z",
  "processing_time_seconds": 12.3,
  "immediate_actions": [...],
  "primary_recommendation": {
    "option": "Use alias part PN-88231-B from Houston IAH",
    "estimated_time_to_resolution": "1-2 hours",
    "estimated_distance": "239 miles",
    "total_financial_impact": "$26,540"
  },
  "alternatives": [...],
  "feasibility_analysis": {...},
  "network_insights": {...},
  "risk_mitigation": {...}
}
```

**Full example:** `new_plugin_output.json`

---

## 📚 Essential Files

| File | Purpose |
|------|---------|
| **DOTNET_INTEGRATION_GUIDE.md** | Complete integration guide with C# examples |
| **requirements.txt** | Python dependencies |
| **input_format_final.json** | Complete input example |
| **new_plugin_output.json** | Complete output example |
| **test_new_plugin.py** | Test script |
| **.env** | Configuration (add your API key) |

---

## ⚡ Performance

- **First Request:** 8-15 seconds
- **Cached Request:** <0.1 seconds
- **Enable caching:** Set `ENABLE_CACHING=true` in `.env`

---

## 🆘 Troubleshooting

| Issue | Solution |
|-------|----------|
| "Module not found" | Run `pip install -r requirements.txt` |
| "API Key Error" | Check `LLM_API_KEY` in `.env` |
| "Invalid input" | Ensure input is an **array** format |
| "Slow performance" | Enable caching in `.env` |

**Full troubleshooting guide:** See `DOTNET_INTEGRATION_GUIDE.md`

---

## 📞 Support

For questions, contact the AI development team.

**Start here:** Read [`DOTNET_INTEGRATION_GUIDE.md`](DOTNET_INTEGRATION_GUIDE.md) for complete integration instructions with C# code examples.

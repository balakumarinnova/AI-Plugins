# How to Run the AI Recommendation Plugin

## ⚠️ Important: Don't Run Plugin Files Directly!

The files inside `ai_recommendation_plugin/` (like `plugin.py`, `config.py`, etc.) are **module files** and should **NOT** be run directly with `python plugin.py`. They are designed to be imported and used by other scripts.

---

## ✅ Correct Ways to Run the Plugin

### Option 1: Use the Test Script (Recommended for Testing)

This is the **easiest way** to test if the plugin works:

```bash
# Navigate to the plugin directory
cd "C:\Users\manikumar.valavala\Documents\AI Recommendation"

# Run the test script
python test_new_plugin.py
```

**What it does:**
- Loads sample input from `input_format_final.json`
- Calls the plugin to generate recommendations
- Saves output to `new_plugin_output.json`
- Displays results in the console

---

### Option 2: Use in Your Own Python Script

Create a new Python script (e.g., `my_script.py`) in the same directory:

```python
from ai_recommendation_plugin import RecommendationPlugin

# Initialize the plugin
plugin = RecommendationPlugin()

# Prepare your input data (as an array)
input_data = [
    {
        "anomaly_id": "ANO-2401",
        "part_no": "PN-88231",
        "type": "Missing At Airline",
        "severity": "Critical",
        # ... other required fields
    }
]

# Get recommendations
recommendations = plugin.get_recommendations(input_data=input_data)

# Use the results
print(f"Anomaly ID: {recommendations['anomaly_id']}")
print(f"Primary Recommendation: {recommendations['primary_recommendation']['option']}")
```

Then run:
```bash
python my_script.py
```

---

### Option 3: Use from a JSON File

```python
from ai_recommendation_plugin import RecommendationPlugin

plugin = RecommendationPlugin()

# Load from file and save to file
recommendations = plugin.get_recommendations(
    input_file="input_format_final.json",
    output_file="my_output.json"
)

print("Recommendations generated!")
```

---

### Option 4: Run as REST API (For .NET Integration)

Create `api_server.py`:

```python
from flask import Flask, request, jsonify
from ai_recommendation_plugin import RecommendationPlugin

app = Flask(__name__)
plugin = RecommendationPlugin()

@app.route('/api/recommendations', methods=['POST'])
def get_recommendations():
    try:
        input_data = request.get_json()
        recommendations = plugin.get_recommendations(input_data=input_data)
        return jsonify(recommendations), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy"}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
```

Then run:
```bash
python api_server.py
```

The API will be available at `http://localhost:5000`

---

## 🔍 Why Can't You Run `plugin.py` Directly?

The error you saw:
```
ImportError: attempted relative import with no known parent package
```

This happens because `plugin.py` uses **relative imports**:
```python
from .config import Config  # The dot (.) means "from the same package"
```

Python doesn't know what package `plugin.py` belongs to when you run it directly. It only works when imported as part of the `ai_recommendation_plugin` package.

---

## 📋 Quick Start for Backend Team

### Step 1: Install Dependencies
```bash
cd "C:\Users\manikumar.valavala\Documents\AI Recommendation"
pip install -r requirements.txt
```

### Step 2: Configure Environment
Make sure `.env` file has your LLM credentials:
```env
LLM_PROVIDER=azure_openai
LLM_API_KEY=your-api-key
LLM_ENDPOINT=your-endpoint
LLM_MODEL=gpt-4
```

### Step 3: Test It Works
```bash
python test_new_plugin.py
```

Expected output:
```
✓ Input validation successful
✓ Recommendations generated in 12.3s
✓ Output saved to new_plugin_output.json
```

### Step 4: Integrate into .NET
See `DOTNET_INTEGRATION_GUIDE.md` for complete integration instructions.

---

## 📁 File Structure

```
AI Recommendation/
├── ai_recommendation_plugin/     # Package (don't run files here directly!)
│   ├── __init__.py
│   ├── plugin.py                 # ❌ Don't run directly
│   ├── config.py                 # ❌ Don't run directly
│   ├── models.py                 # ❌ Don't run directly
│   └── ...
├── test_new_plugin.py            # ✅ Run this to test
├── input_format_final.json       # Sample input
├── requirements.txt              # Dependencies
└── .env                          # Configuration
```

---

## 🆘 Troubleshooting

### "Module not found: ai_recommendation_plugin"
**Solution:** Make sure you're running from the `AI Recommendation` directory, not from inside `ai_recommendation_plugin/`

### "No module named 'flask'"
**Solution:** Install dependencies: `pip install -r requirements.txt`

### "Missing .env file"
**Solution:** Create `.env` file with your LLM API credentials

---

## 📞 Summary

**To test the plugin:**
```bash
python test_new_plugin.py
```

**To use in your code:**
```python
from ai_recommendation_plugin import RecommendationPlugin
plugin = RecommendationPlugin()
recommendations = plugin.get_recommendations(input_data=your_data)
```

**For .NET integration:**
See `DOTNET_INTEGRATION_GUIDE.md`

"""
Python integration example for Forecast Visualization Plugin
Shows how to use the plugin programmatically from Python
"""
import requests
from typing import Dict, List, Optional
import json


class ForecastClient:
    """Python client for Forecast Visualization Plugin"""
    
    def __init__(self, base_url: str = "http://localhost:5000"):
        """Initialize client with base URL"""
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
    
    def get_parts(self) -> List[str]:
        """Get list of available part numbers"""
        response = self.session.get(f"{self.base_url}/api/parts")
        response.raise_for_status()
        data = response.json()
        return data.get('parts', [])
    
    def get_stats(self) -> Dict:
        """Get summary statistics"""
        response = self.session.get(f"{self.base_url}/api/stats")
        response.raise_for_status()
        data = response.json()
        return data.get('stats', {})
    
    def get_forecast_data(self,
                         part_number: Optional[str] = None,
                         start_date: Optional[str] = None,
                         end_date: Optional[str] = None) -> Dict:
        """
        Get forecast data with optional filters
        
        Args:
            part_number: Filter by part number
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            
        Returns:
            Dictionary with forecast data
        """
        params = {'format': 'json'}
        if part_number:
            params['part_number'] = part_number
        if start_date:
            params['start_date'] = start_date
        if end_date:
            params['end_date'] = end_date
        
        response = self.session.get(f"{self.base_url}/api/forecast", params=params)
        response.raise_for_status()
        return response.json()
    
    def get_forecast_chart_html(self,
                                part_number: Optional[str] = None,
                                start_date: Optional[str] = None,
                                end_date: Optional[str] = None) -> str:
        """
        Get forecast chart as HTML
        
        Args:
            part_number: Filter by part number
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            
        Returns:
            HTML string with interactive chart
        """
        params = {'format': 'html'}
        if part_number:
            params['part_number'] = part_number
        if start_date:
            params['start_date'] = start_date
        if end_date:
            params['end_date'] = end_date
        
        response = self.session.get(f"{self.base_url}/api/forecast", params=params)
        response.raise_for_status()
        return response.text
    
    def generate_custom_chart(self, data: Dict) -> str:
        """
        Generate custom chart from your own data
        
        Args:
            data: Dictionary with chart data
                {
                    'timestamps': [...],
                    'actual': [...],
                    'forecast_7day': [...],
                    'forecast_30day': [...],
                    'lower_bound': [...],
                    'upper_bound': [...],
                    'title': 'Chart Title'
                }
        
        Returns:
            HTML string with chart
        """
        response = self.session.post(
            f"{self.base_url}/api/chart",
            json=data,
            headers={'Content-Type': 'application/json'}
        )
        response.raise_for_status()
        result = response.json()
        return result.get('html', '')
    
    def is_healthy(self) -> bool:
        """Check if service is healthy"""
        try:
            response = self.session.get(f"{self.base_url}/health", timeout=5)
            return response.status_code == 200
        except:
            return False


# Example Usage
def main():
    """Example usage of the Forecast Client"""
    
    # Initialize client
    client = ForecastClient("http://localhost:5000")
    
    # Check health
    if not client.is_healthy():
        print("❌ Service is not available!")
        return
    
    print("✅ Service is healthy\n")
    
    # Get statistics
    stats = client.get_stats()
    print("📊 Summary Statistics:")
    print(f"  Total Records: {stats.get('total_records', 0):,}")
    print(f"  Unique Parts: {stats.get('unique_parts', 0):,}")
    print(f"  Date Range: {stats.get('date_range', ['N/A', 'N/A'])[0]} to {stats.get('date_range', ['N/A', 'N/A'])[1]}")
    print(f"  Avg Consumption: {stats.get('avg_consumption', 0):.2f}\n")
    
    # Get parts list
    parts = client.get_parts()
    print(f"📦 Available Parts: {len(parts)}")
    for part in parts[:5]:
        print(f"  - {part}")
    print()
    
    # Get forecast data for a specific part
    if parts:
        print(f"📈 Getting forecast for: {parts[0]}")
        forecast = client.get_forecast_data(
            part_number=parts[0],
            start_date="2023-01-01",
            end_date="2023-12-31"
        )
        
        if forecast.get('success'):
            data = forecast.get('data', {})
            print(f"  Data Points: {len(data.get('timestamps', []))}")
            print(f"  First Date: {data.get('timestamps', ['N/A'])[0]}")
            print(f"  Last Date: {data.get('timestamps', ['N/A'])[-1]}")
            print()
        
        # Get chart HTML
        print("🎨 Generating chart...")
        chart_html = client.get_forecast_chart_html(part_number=parts[0])
        
        # Save to file
        with open('forecast_chart.html', 'w', encoding='utf-8') as f:
            f.write(chart_html)
        print("✅ Chart saved to forecast_chart.html\n")
    
    # Example: Generate custom chart
    print("🎨 Generating custom chart...")
    custom_data = {
        'timestamps': ['2023-01-01', '2023-01-02', '2023-01-03', '2023-01-04', '2023-01-05'],
        'actual': [100, 120, 110, 130, 125],
        'forecast_7day': [105, 115, 115, 125, 120],
        'forecast_30day': [110, 120, 120, 130, 125],
        'lower_bound': [90, 100, 95, 110, 105],
        'upper_bound': [120, 140, 130, 150, 145],
        'title': 'Custom Forecast Example'
    }
    
    custom_chart = client.generate_custom_chart(custom_data)
    
    with open('custom_chart.html', 'w', encoding='utf-8') as f:
        f.write(custom_chart)
    print("✅ Custom chart saved to custom_chart.html\n")


# Direct module usage (without API)
def direct_usage_example():
    """Example of using the modules directly without REST API"""
    from data_processor import DataProcessor
    from forecast_visualizer import ForecastVisualizer
    from config import Config
    
    # Initialize
    config = Config()
    processor = DataProcessor('train_data.csv')
    visualizer = ForecastVisualizer(config)
    
    # Load and process data
    processor.load_data(max_rows=1000)
    forecast_data = processor.get_forecast_data()
    
    # Generate chart
    chart_html = visualizer.create_forecast_chart(
        forecast_data,
        title="Direct Module Usage Example"
    )
    
    # Save
    with open('direct_usage_chart.html', 'w', encoding='utf-8') as f:
        f.write(chart_html)
    
    print("✅ Direct usage chart saved to direct_usage_chart.html")


if __name__ == "__main__":
    print("=" * 60)
    print("  Forecast Visualization Plugin - Python Client Example")
    print("=" * 60)
    print()
    
    # Run API client example
    main()
    
    print("\n" + "=" * 60)
    print("  Direct Module Usage Example")
    print("=" * 60)
    print()
    
    # Run direct usage example
    try:
        direct_usage_example()
    except Exception as e:
        print(f"❌ Error in direct usage: {e}")

"""
Script to generate a static HTML file with the forecast graph
This creates forecast_graph.html that can be opened directly in a browser
"""
from config import Config
from data_processor import DataProcessor
from forecast_visualizer import ForecastVisualizer

def generate_static_graph():
    """Generate a static HTML file with the forecast graph"""
    print("Generating static forecast graph...")
    
    # Initialize components
    config = Config()
    data_processor = DataProcessor(config.DATA_FILE)
    visualizer = ForecastVisualizer(config)
    
    # Load data
    try:
        data_processor.load_data(max_rows=config.MAX_ROWS)
        print(f"[OK] Data loaded: {len(data_processor.df)} records")
    except Exception as e:
        print(f"[ERROR] Failed to load data: {e}")
        return
    
    # Get forecast data
    forecast_data = data_processor.get_forecast_data()
    
    # Create chart
    title = "Parts Demand Prediction - All Parts"
    chart_html = visualizer.create_forecast_chart(forecast_data, title=title)
    
    # Save to file
    output_file = "forecast_graph.html"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(chart_html)
    
    print(f"[OK] Graph saved to {output_file}")
    print(f"Open {output_file} in your browser to view the forecast.")

if __name__ == "__main__":
    generate_static_graph()

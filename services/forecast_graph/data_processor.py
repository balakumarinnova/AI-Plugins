"""
Data processing utilities for forecast visualization
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta

class DataProcessor:
    """Handles data loading, processing, and transformation"""
    
    def __init__(self, file_path: str):
        """Initialize with data file path"""
        self.file_path = file_path
        self.df = None
        
    def load_data(self, max_rows: Optional[int] = None) -> pd.DataFrame:
        """Load data from CSV file"""
        try:
            self.df = pd.read_csv(self.file_path, nrows=max_rows)
            # Convert timestamp to datetime
            if 'timestamp' in self.df.columns:
                self.df['timestamp'] = pd.to_datetime(self.df['timestamp'])
            return self.df
        except Exception as e:
            raise Exception(f"Error loading data: {str(e)}")
    
    def get_forecast_data(self, 
                         part_number: Optional[str] = None,
                         start_date: Optional[str] = None,
                         end_date: Optional[str] = None) -> Dict:
        """
        Extract forecast data for visualization
        
        Args:
            part_number: Filter by specific part number
            start_date: Start date for filtering
            end_date: End date for filtering
            
        Returns:
            Dictionary with processed data for visualization
        """
        if self.df is None:
            self.load_data()
        
        df = self.df.copy()
        
        # Filter by part number if specified
        if part_number and 'Part Number (OEM)' in df.columns:
            df = df[df['Part Number (OEM)'] == part_number]
        
        # Filter by date range if specified
        if start_date and 'timestamp' in df.columns:
            df = df[df['timestamp'] >= pd.to_datetime(start_date)]
        if end_date and 'timestamp' in df.columns:
            df = df[df['timestamp'] <= pd.to_datetime(end_date)]
        
        # Sort by timestamp
        if 'timestamp' in df.columns:
            df = df.sort_values('timestamp')
        
        # Aggregate by date to get one row per unique date
        if 'timestamp' in df.columns:
            date_col = df['timestamp'].dt.strftime('%Y-%m-%d')
            agg_dict = {}
            
            if 'Expected Consumption' in df.columns:
                agg_dict['Expected Consumption'] = 'sum'
            if 'Forecast 7-Day' in df.columns:
                agg_dict['Forecast 7-Day'] = 'sum'
            if 'Forecast 30-Day' in df.columns:
                agg_dict['Forecast 30-Day'] = 'sum'
            if 'Min Stock' in df.columns:
                agg_dict['Min Stock'] = 'min'
            if 'Max Stock' in df.columns:
                agg_dict['Max Stock'] = 'max'
            
            df_agg = df.assign(date_str=date_col).groupby('date_str', sort=True).agg(agg_dict).reset_index()
        else:
            df_agg = df
        
        # Prepare data for visualization
        result = {
            'timestamps': df_agg['date_str'].tolist() if 'date_str' in df_agg.columns else list(range(len(df_agg))),
            'actual': df_agg['Expected Consumption'].tolist() if 'Expected Consumption' in df_agg.columns else [],
            'forecast_7day': df_agg['Forecast 7-Day'].tolist() if 'Forecast 7-Day' in df_agg.columns else [],
            'forecast_30day': df_agg['Forecast 30-Day'].tolist() if 'Forecast 30-Day' in df_agg.columns else [],
        }
        
        # Get confidence intervals (bounds)
        if 'Min Stock' in df_agg.columns and 'Max Stock' in df_agg.columns:
            result['lower_bound'] = df_agg['Min Stock'].tolist()
            result['upper_bound'] = df_agg['Max Stock'].tolist()
        else:
            result['lower_bound'], result['upper_bound'] = self._calculate_confidence_intervals(
                df_agg['Expected Consumption'].values if 'Expected Consumption' in df_agg.columns else []
            )
        
        return result
    
    def _calculate_confidence_intervals(self, data: np.ndarray, confidence: float = 0.95) -> Tuple[List, List]:
        """Calculate confidence intervals based on historical data"""
        if len(data) == 0:
            return [], []
        
        mean = np.mean(data)
        std = np.std(data)
        
        # Simple confidence interval calculation
        margin = 1.96 * std  # 95% confidence
        
        lower = [max(0, mean - margin)] * len(data)
        upper = [mean + margin] * len(data)
        
        return lower, upper
    
    def get_unique_parts(self) -> List[str]:
        """Get list of unique part numbers"""
        if self.df is None:
            self.load_data()
        
        if 'Part Number (OEM)' in self.df.columns:
            return sorted(self.df['Part Number (OEM)'].unique().tolist())
        return []
    
    def get_date_range(self) -> Tuple[str, str]:
        """Get min and max dates from dataset"""
        if self.df is None:
            self.load_data()
        
        if 'timestamp' in self.df.columns:
            min_date = self.df['timestamp'].min().strftime('%Y-%m-%d')
            max_date = self.df['timestamp'].max().strftime('%Y-%m-%d')
            return min_date, max_date
        return '', ''
    
    def get_summary_stats(self) -> Dict:
        """Get summary statistics for the dataset"""
        if self.df is None:
            self.load_data()
        
        stats = {
            'total_records': len(self.df),
            'unique_parts': len(self.df['Part Number (OEM)'].unique()) if 'Part Number (OEM)' in self.df.columns else 0,
            'date_range': self.get_date_range(),
        }
        
        if 'Expected Consumption' in self.df.columns:
            stats['avg_consumption'] = float(self.df['Expected Consumption'].mean())
            stats['max_consumption'] = float(self.df['Expected Consumption'].max())
            stats['min_consumption'] = float(self.df['Expected Consumption'].min())
        
        return stats

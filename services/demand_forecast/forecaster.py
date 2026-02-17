"""
Forecaster - Prediction Engine
Generates demand forecasts using the best trained model
"""

import pandas as pd
import numpy as np
import joblib
import json
import os
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')


class Forecaster:
    """Demand forecasting engine"""
    
    def __init__(self, models_dir='./models/', data_path='./data/raw/master_data_dummy.csv'):
        self.models_dir = models_dir
        self.data_path = data_path
        self.model = None
        self.model_name = None
        self.feature_cols = None
        self.df = None
        
    def load_best_model(self):
        """Load the best trained model"""
        # Load best model info
        best_model_path = os.path.join(self.models_dir, 'best_model_info.json')
        
        if not os.path.exists(best_model_path):
            raise FileNotFoundError("No trained model found. Please run train_models.py first.")
        
        with open(best_model_path, 'r') as f:
            best_model_info = json.load(f)
        
        self.model_name = best_model_info['best_model']
        
        # Load the model
        model_files = {
            'Prophet': 'prophet_model.pkl',
            'ARIMA': 'arima_model.pkl',
            'LSTM': 'lstm_model.h5',
            'XGBoost': 'xgboost_model.pkl'
        }
        
        model_path = os.path.join(self.models_dir, model_files[self.model_name])
        
        if self.model_name == 'LSTM':
            from tensorflow import keras
            self.model = keras.models.load_model(model_path)
            scaler_path = os.path.join(self.models_dir, 'lstm_scaler.pkl')
            self.scaler = joblib.load(scaler_path)
        else:
            self.model = joblib.load(model_path)
        
        # Load feature columns (for XGBoost/LSTM)
        feature_path = os.path.join(self.models_dir, 'feature_columns.pkl')
        if os.path.exists(feature_path):
            self.feature_cols = joblib.load(feature_path)
        
        print(f"✓ Loaded {self.model_name} model")
        
    def load_data(self):
        """Load historical data"""
        if self.df is None:
            self.df = pd.read_csv(self.data_path)
            self.df['timestamp'] = pd.to_datetime(self.df['Last Update (Timestamp)'])
        return self.df
    
    def get_part_history(self, part_number, serial_number=None):
        """Get historical data for a specific part"""
        self.load_data()
        
        # Filter by part number
        part_data = self.df[self.df['Part Number (OEM)'] == part_number].copy()
        
        # Optionally filter by serial number
        if serial_number:
            part_data = part_data[part_data['Serial Number'] == serial_number].copy()
        
        # Sort by timestamp
        part_data = part_data.sort_values('timestamp')
        
        return part_data
    
    def calculate_confidence_score(self, part_data):
        """Calculate confidence score for the prediction"""
        latest = part_data.iloc[-1]
        
        # Factor 1: Data quality (0-1)
        data_quality = float(latest['Data Quality Score'].replace('%', '')) / 100
        
        # Factor 2: Pattern consistency (based on consumption std)
        consumption = part_data['Expected Consumption'].values
        std_consumption = np.std(consumption)
        pattern_consistency = 1 / (1 + std_consumption) if std_consumption > 0 else 0.9
        
        # Factor 3: Health-based confidence
        health_index = float(latest['Health Index'].split('/')[0])
        health_confidence = health_index / 100
        
        # Factor 4: Anomaly score (inverse - lower is better)
        anomaly_score = float(latest['Anomaly Score'].split('(')[0].strip())
        anomaly_confidence = 1 - min(anomaly_score, 1.0)
        
        # Factor 5: RUL confidence
        rul_percentage = float(latest['RUL'].split('(')[1].replace('%)', ''))
        rul_confidence = rul_percentage / 100
        
        # Weighted combination
        confidence = (
            0.25 * data_quality +
            0.20 * pattern_consistency +
            0.20 * health_confidence +
            0.20 * anomaly_confidence +
            0.15 * rul_confidence
        )
        
        return round(confidence * 100, 1)
    
    def get_confidence_level(self, score):
        """Convert confidence score to level"""
        if score >= 80:
            return 'HIGH'
        elif score >= 60:
            return 'MEDIUM'
        else:
            return 'LOW'
    
    def prepare_features(self):
        """Prepare features for all parts using DataProcessor"""
        if self.df is None:
            self.load_data()
            
        print("Preparing features for inference...")
        
        # We need to import DataProcessor here to avoid circular imports
        # or we just rely on the fact that we can import it
        try:
            from data_processor import DataProcessor
        except ImportError:
            import sys
            sys.path.append(os.getcwd())
            from data_processor import DataProcessor
            
        # Initialize processor
        processor = DataProcessor(self.data_path)
        
        # Run pipeline to get processed features
        # Note: We don't need to split, just get the full processed dataframe
        processor.load_data()
        processor.extract_numeric_features()
        processor.create_time_features()
        # processor.create_lag_features() # Removed in training
        # processor.create_rolling_features() # Removed in training
        processor.encode_categorical_features()
        processor.create_interaction_features()
        processor.handle_missing_values()
        
        # We need to match the columns expected by the model
        if self.feature_cols:
            # Add missing columns (e.g. from one-hot encoding that might be missing in subset)
            for col in self.feature_cols:
                if col not in processor.df.columns:
                    processor.df[col] = 0
            
            # Select ordered features
            self.processed_df = processor.df
        else:
            self.processed_df = processor.df
            
        print("✓ Features prepared")

    def predict_demand_date(self, part_number, serial_number=None):
        """Predict when the part will be needed next using ML + Physics Hybrid"""
        print(f"\nForecasting demand for: {part_number}")
        if serial_number:
            print(f"Serial Number: {serial_number}")
        
        # Get historical data (raw)
        part_data = self.get_part_history(part_number, serial_number)
        
        if len(part_data) == 0:
            return {
                'status': 'error',
                'error': f'No historical data found for part number: {part_number}',
                'part_number': part_number,
                'serial_number': serial_number
            }
        
        # Prepare features if not ready
        if not hasattr(self, 'processed_df') or self.processed_df is None:
            self.prepare_features()
            
        # Get the specific row for inference (latest data point)
        # We filter the processed_df for this part
        subset = self.processed_df[self.processed_df['Part Number (OEM)'] == part_number]
        if serial_number:
            subset = subset[subset['Serial Number'] == serial_number]
            
        if len(subset) == 0:
             # Fallback to raw data logic if processing failed
             print("⚠ Warning: processed data not found, falling back to rule-based only")
             ml_consumption_rate = None
        else:
            # Get latest row
            latest_features = subset.sort_values('timestamp').iloc[-1]
            
            # Extract feature vector
            if self.feature_cols:
                X = latest_features[self.feature_cols].values.reshape(1, -1)
                
                # Make Prediction
                if self.model_name == 'LSTM':
                    # LSTM needs 3D input, skipping for now as we chose XGBoost
                    ml_consumption_rate = None 
                else:
                    try:
                        ml_consumption_rate = float(self.model.predict(X)[0])
                        # Ensure non-negative
                        ml_consumption_rate = max(0.1, ml_consumption_rate)
                        print(f"ML Predicted Monthly Consumption: {ml_consumption_rate:.2f}")
                    except Exception as e:
                        print(f"ML Prediction failed: {e}")
                        ml_consumption_rate = None
            else:
                ml_consumption_rate = None
        
        # --- HYBRID FORECASTING LOGIC ---
        
        # Get raw historical stats
        consumption = part_data['Expected Consumption'].values
        avg_consumption = np.mean(consumption)
        
        # Use ML rate if available, otherwise historical average
        final_consumption_rate = ml_consumption_rate if ml_consumption_rate else avg_consumption
        
        # Get latest status
        latest = part_data.iloc[-1]
        historical_date = pd.to_datetime(latest['timestamp'])
        today = datetime.now()
        
        # Extract key metrics (Moved up to be available for both branches)
        rul_hours = float(latest['RUL'].split()[0])
        rul_percentage = float(latest['RUL'].split('(')[1].replace('%)', '')) / 100
        health_index = float(latest['Health Index'].split('/')[0])
        failure_prob = float(latest['Failure Probability'].replace('%', ''))
        cycles_remaining = latest['Cycles Remaining']

        # --- HYBRID FORECASTING LOGIC ---
        
        # Determine forecasting mode
        is_specific_serial = serial_number is not None
        
        if is_specific_serial:
            # === MODE 1: SPECIFIC ASSET FAILURE PREDICTION (RUL-BASED) ===
            # Prediction: When will THIS specific unit fail?
            
            print("Mode: Specific Serial Number (RUL-Based Physics)")
            
            critical_threshold = 0.20
            
            if rul_percentage <= critical_threshold:
                days_until_demand = np.random.randint(1, 8)
                reasoning = "Critical RUL threshold reached - immediate replacement needed"
            else:
                # Use ML-adjusted usage rate for better accuracy
                usage_intensity = final_consumption_rate / (avg_consumption + 0.01)
                adjusted_weekly_usage = (avg_consumption * 7 / 30) * usage_intensity
                
                # Calculate time to failure
                weeks_until_critical = (rul_percentage - critical_threshold) * cycles_remaining / (adjusted_weekly_usage * 52 + 0.01)
                days_until_demand = int(weeks_until_critical * 7)
                
                # Adjust based on failure probability
                if failure_prob > 5.0:
                    days_until_demand = int(days_until_demand * 0.7)
                elif failure_prob > 2.0:
                    days_until_demand = int(days_until_demand * 0.85)
                    
                reasoning = f"Based on asset RUL ({rul_percentage:.0%}) and usage intensity"

        else:
            # === MODE 2: FLEET DEMAND / INVENTORY PREDICTION (CONSUMPTION-BASED) ===
            # Prediction: When do we need to buy more parts for the fleet?
            
            print("Mode: Fleet Demand (Inventory/Consumption-Based)")
            
            current_stock = int(latest['Quantity'])
            daily_usage_rate = final_consumption_rate / 30.0  # Units per day
            
            if current_stock == 0:
                # No stock -> Immediate demand
                days_until_demand = np.random.randint(1, 5)  # 1-4 days (Urgent)
                reasoning = "Stockout detected - immediate replenishment required"
            else:
                # Calculate days until stock depletion
                # Safety buffer: Reorder when we hit 10% of monthly consumption (approx 1-3 days supply)
                safety_stock = final_consumption_rate * 0.1
                available_to_consume = max(0, current_stock - safety_stock)
                
                if daily_usage_rate > 0:
                    days_until_demand = int(available_to_consume / daily_usage_rate)
                else:
                    days_until_demand = 30 # Default if low usage
                    
                # If very low usage but valid stock, it might be a long time
                reasoning = f"Based on stock runoff (Stock: {current_stock}, Rate: {final_consumption_rate:.1f}/mo)"

        # Cap predictions for relevance (Strategy: Inventory forecasts are short-term, Asset forecasts can be long)
        if not is_specific_serial:
            # Inventory forecasts shouldn't really go beyond a year usually, but let's be dynamic
            days_until_demand = max(1, min(days_until_demand, 365))
        else:
            # Specific assets might last years, that's OK. But maybe cap at 2 years for planning horizon.
            days_until_demand = max(1, min(days_until_demand, 730))
        
        # Calculate dates
        predicted_date = today + timedelta(days=days_until_demand)
        actual_days_until_demand = (predicted_date - today).days
        
        range_days = min(int(actual_days_until_demand * 0.1), 7)
        range_days = max(range_days, 1)
        
        date_range_start = predicted_date - timedelta(days=range_days)
        date_range_end = predicted_date + timedelta(days=range_days)
        
        # Calculate confidence
        confidence_score = self.calculate_confidence_score(part_data)
        if latest['Part Criticality'] == 'AOG Critical':
            confidence_score = min(confidence_score * 1.1, 100.0)
            
        # Demand Quantity is the ML prediction
        demand_quantity = max(1, int(np.ceil(final_consumption_rate)))
        
        result = {
            'status': 'success',
            'part_information': {
                'part_number': part_number,
                'description': latest['Description'],
                'ata_chapter': str(latest['ATA Chapter']),
                'criticality': latest['Part Criticality']
            },
            'forecast_prediction': {
                'predicted_date': predicted_date.strftime('%Y-%m-%d'),
                'days_until_demand': int(actual_days_until_demand),
                'date_range': {
                    'start': date_range_start.strftime('%Y-%m-%d'),
                    'end': date_range_end.strftime('%Y-%m-%d')
                },
                'demand_quantity': int(demand_quantity),
                'confidence_score': float(confidence_score),
                'confidence_level': self.get_confidence_level(confidence_score)
            },
            'current_status': {
                'rul_hours': float(rul_hours),
                'rul_percentage': float(rul_percentage * 100),
                'health_index': float(health_index),
                'failure_probability': float(failure_prob),
                'stock_available': int(latest['Quantity']),
                'stock_status': latest['Stock Status']
            },
            'metadata': {
                'forecast_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'model_used': f"{self.model_name.upper()} (Hybrid)",
                'data_points': len(part_data)
            }
        }
        
        return result


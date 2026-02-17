"""
Model Trainer - Train and Evaluate Time Series Models
Trains Prophet, ARIMA, LSTM, and XGBoost models and selects the best one
"""

import pandas as pd
import numpy as np
import joblib
import json
import os
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Prophet
from prophet import Prophet

# ARIMA
from statsmodels.tsa.arima.model import ARIMA

# LSTM
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
from tensorflow.keras.callbacks import EarlyStopping
from sklearn.preprocessing import MinMaxScaler

# XGBoost
import xgboost as xgb

# Metrics
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score


class ModelTrainer:
    """Train and evaluate all forecasting models"""
    
    def __init__(self, models_dir='./models/'):
        self.models_dir = models_dir
        os.makedirs(models_dir, exist_ok=True)
        self.results = {}
        
    def calculate_metrics(self, y_true, y_pred):
        """Calculate evaluation metrics"""
        mse = mean_squared_error(y_true, y_pred)
        rmse = np.sqrt(mse)
        mae = mean_absolute_error(y_true, y_pred)
        mape = np.mean(np.abs((y_true - y_pred) / (y_true + 1))) * 100
        r2 = r2_score(y_true, y_pred)
        
        return {
            'MSE': round(mse, 4),
            'RMSE': round(rmse, 4),
            'MAE': round(mae, 4),
            'MAPE': round(mape, 2),
            'R2': round(r2, 4)
        }
    
    def train_prophet(self, train_df, test_df, target_col='Expected Consumption'):
        """Train Facebook Prophet model"""
        print("\n" + "-"*80)
        print("Training Prophet model...")
        
        # Prepare data in Prophet format
        prophet_train = pd.DataFrame({
            'ds': pd.to_datetime(train_df['timestamp']),
            'y': train_df[target_col]
        })
        
        # Initialize and train Prophet
        model = Prophet(
            yearly_seasonality=True,
            weekly_seasonality=True,
            daily_seasonality=False,
            seasonality_mode='multiplicative',
            changepoint_prior_scale=0.05
        )
        
        model.add_seasonality(name='monthly', period=30.5, fourier_order=5)
        model.fit(prophet_train)
        
        # Predict on test set
        future = pd.DataFrame({'ds': pd.to_datetime(test_df['timestamp'])})
        forecast = model.predict(future)
        predictions = forecast['yhat'].values
        
        # Calculate metrics
        y_test = test_df[target_col].values
        metrics = self.calculate_metrics(y_test, predictions)
        
        # Save model
        model_path = os.path.join(self.models_dir, 'prophet_model.pkl')
        with open(model_path, 'wb') as f:
            joblib.dump(model, f)
        
        print(f"✓ Prophet trained - RMSE: {metrics['RMSE']}")
        self.results['Prophet'] = metrics
        
        return model, metrics
    
    def train_arima(self, train_df, test_df, target_col='Expected Consumption'):
        """Train ARIMA model"""
        print("\n" + "-"*80)
        print("Training ARIMA model...")
        
        # Use aggregated time series (average across all parts)
        train_series = train_df.groupby('timestamp')[target_col].mean().values
        test_series = test_df.groupby('timestamp')[target_col].mean().values
        
        # Train ARIMA with auto-selected order
        try:
            model = ARIMA(train_series, order=(2, 1, 2))
            fitted_model = model.fit()
            
            # Forecast
            predictions = fitted_model.forecast(steps=len(test_series))
            
            # Calculate metrics
            metrics = self.calculate_metrics(test_series, predictions)
            
            # Save model
            model_path = os.path.join(self.models_dir, 'arima_model.pkl')
            joblib.dump(fitted_model, model_path)
            
            print(f"✓ ARIMA trained - RMSE: {metrics['RMSE']}")
            self.results['ARIMA'] = metrics
            
            return fitted_model, metrics
        except Exception as e:
            print(f"✗ ARIMA training failed: {e}")
            self.results['ARIMA'] = {'RMSE': 999999, 'MAE': 999999}
            return None, self.results['ARIMA']
    
    def train_lstm(self, train_df, test_df, feature_cols, target_col='Expected Consumption'):
        """Train LSTM model"""
        print("\n" + "-"*80)
        print("Training LSTM model...")
        
        sequence_length = 10
        
        # Prepare data
        X_train = train_df[feature_cols].values
        y_train = train_df[target_col].values
        X_test = test_df[feature_cols].values
        y_test = test_df[target_col].values
        
        # Scale data
        scaler = MinMaxScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        # Create sequences
        def create_sequences(data, target, seq_len):
            X, y = [], []
            for i in range(len(data) - seq_len):
                X.append(data[i:i + seq_len])
                y.append(target[i + seq_len])
            return np.array(X), np.array(y)
        
        X_train_seq, y_train_seq = create_sequences(X_train_scaled, y_train, sequence_length)
        X_test_seq, y_test_seq = create_sequences(X_test_scaled, y_test, sequence_length)
        
        if len(X_train_seq) == 0:
            print("✗ Not enough data for LSTM sequences")
            self.results['LSTM'] = {'RMSE': 999999, 'MAE': 999999}
            return None, self.results['LSTM']
        
        # Build LSTM model
        model = Sequential([
            LSTM(64, activation='relu', return_sequences=True, input_shape=(X_train_seq.shape[1], X_train_seq.shape[2])),
            Dropout(0.2),
            LSTM(32, activation='relu'),
            Dropout(0.2),
            Dense(16, activation='relu'),
            Dense(1)
        ])
        
        model.compile(optimizer='adam', loss='mse', metrics=['mae'])
        
        # Train
        early_stop = EarlyStopping(monitor='loss', patience=5, restore_best_weights=True)
        model.fit(X_train_seq, y_train_seq, epochs=30, batch_size=64, 
                  validation_split=0.1, callbacks=[early_stop], verbose=0)
        
        # Predict
        predictions = model.predict(X_test_seq, verbose=0).flatten()
        
        # Calculate metrics
        metrics = self.calculate_metrics(y_test_seq, predictions)
        
        # Save model
        model_path = os.path.join(self.models_dir, 'lstm_model.h5')
        model.save(model_path)
        scaler_path = os.path.join(self.models_dir, 'lstm_scaler.pkl')
        joblib.dump(scaler, scaler_path)
        
        print(f"✓ LSTM trained - RMSE: {metrics['RMSE']}")
        self.results['LSTM'] = metrics
        
        return model, metrics
    
    def train_xgboost(self, train_df, test_df, feature_cols, target_col='Expected Consumption'):
        """Train XGBoost model"""
        print("\n" + "-"*80)
        print("Training XGBoost model...")
        
        # Prepare data
        X_train = train_df[feature_cols]
        y_train = train_df[target_col]
        X_test = test_df[feature_cols]
        y_test = test_df[target_col]
        
        # XGBoost parameters
        params = {
            'objective': 'reg:squarederror',
            'max_depth': 6,
            'learning_rate': 0.1,
            'n_estimators': 200,
            'subsample': 0.8,
            'colsample_bytree': 0.8,
            'min_child_weight': 3,
            'gamma': 0.1,
            'reg_alpha': 0.1,
            'reg_lambda': 1.0,
            'random_state': 42
        }
        
        # Train model
        model = xgb.XGBRegressor(**params)
        model.fit(X_train, y_train, verbose=False)
        
        # Predict
        predictions = model.predict(X_test)
        
        # Calculate metrics
        metrics = self.calculate_metrics(y_test.values, predictions)
        
        # Save model
        model_path = os.path.join(self.models_dir, 'xgboost_model.pkl')
        joblib.dump(model, model_path)
        
        # Save feature columns
        feature_path = os.path.join(self.models_dir, 'feature_columns.pkl')
        joblib.dump(feature_cols, feature_path)
        
        print(f"✓ XGBoost trained - RMSE: {metrics['RMSE']}")
        self.results['XGBoost'] = metrics
        
        return model, metrics
    
    def train_all_models(self, train_df, test_df, feature_cols):
        """Train all models and select the best one"""
        print("="*80)
        print("MODEL TRAINING PIPELINE")
        print("="*80)
        
        target_col = 'Expected Consumption'
        
        # Train all models
        self.train_prophet(train_df, test_df, target_col)
        self.train_arima(train_df, test_df, target_col)
        self.train_lstm(train_df, test_df, feature_cols, target_col)
        self.train_xgboost(train_df, test_df, feature_cols, target_col)
        
        # Find best model
        best_model_name = min(self.results.items(), key=lambda x: x[1]['RMSE'])[0]
        
        # Save results
        results_path = os.path.join(self.models_dir, 'training_results.json')
        with open(results_path, 'w') as f:
            json.dump(self.results, f, indent=4)
        
        # Save best model info
        best_model_info = {
            'best_model': best_model_name,
            'metrics': self.results[best_model_name],
            'trained_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        best_model_path = os.path.join(self.models_dir, 'best_model_info.json')
        with open(best_model_path, 'w') as f:
            json.dump(best_model_info, f, indent=4)
        
        print("\n" + "="*80)
        print("MODEL TRAINING COMPLETE!")
        print("="*80)
        print(f"\nBest Model: {best_model_name}")
        print(f"RMSE: {self.results[best_model_name]['RMSE']}")
        print(f"MAE: {self.results[best_model_name]['MAE']}")
        print("\nAll models saved to:", self.models_dir)
        print("="*80)
        
        return best_model_name, self.results


if __name__ == "__main__":
    # This will be called from a separate training script
    print("Model Trainer module loaded successfully")

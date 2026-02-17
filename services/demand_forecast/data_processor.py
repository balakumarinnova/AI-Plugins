"""
Data Processor - Feature Engineering Pipeline
Loads data and engineers features for demand forecasting models
"""

import pandas as pd
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')


class DataProcessor:
    """Feature engineering pipeline for airline parts demand forecasting"""
    
    def __init__(self, data_path):
        self.data_path = data_path
        self.df = None
        self.feature_columns = []
        
    def load_data(self):
        """Load the raw data"""
        print("Loading data...")
        self.df = pd.read_csv(self.data_path)
        print(f"✓ Loaded {len(self.df):,} rows, {len(self.df.columns)} columns")
        return self
    
    def extract_numeric_features(self):
        """Extract numeric values from formatted string columns"""
        print("Extracting numeric features...")
        
        # Extract RUL hours and percentage
        self.df['RUL_hours'] = self.df['RUL'].str.extract(r'(\d+)').astype(float)
        self.df['RUL_percentage'] = self.df['RUL'].str.extract(r'\((\d+)%\)').astype(float)
        
        # Extract Health Index
        self.df['Health_Index'] = self.df['Health Index'].str.extract(r'(\d+)').astype(float)
        
        # Extract Failure Probability
        self.df['Failure_Probability'] = self.df['Failure Probability'].str.extract(r'([\d.]+)').astype(float)
        
        # Extract Anomaly Score
        self.df['Anomaly_Score'] = self.df['Anomaly Score'].str.extract(r'([\d.]+)').astype(float)
        
        # Extract Cost
        self.df['Cost_USD'] = self.df['Cost (USD)'].str.replace('$', '').str.replace(',', '').astype(float)
        
        # Extract Data Quality Score
        self.df['Data_Quality'] = self.df['Data Quality Score'].str.replace('%', '').astype(float)
        
        print(f"✓ Extracted 7 numeric features")
        return self
    
    def create_time_features(self):
        """Create time-based features from timestamps"""
        print("Creating time-based features...")
        
        # Convert timestamp to datetime
        self.df['timestamp'] = pd.to_datetime(self.df['Last Update (Timestamp)'])
        
        # Extract time components
        self.df['month'] = self.df['timestamp'].dt.month
        self.df['quarter'] = self.df['timestamp'].dt.quarter
        self.df['week_of_year'] = self.df['timestamp'].dt.isocalendar().week
        self.df['day_of_week'] = self.df['timestamp'].dt.dayofweek
        self.df['day_of_year'] = self.df['timestamp'].dt.dayofyear
        
        # Binary features
        self.df['is_weekend'] = (self.df['day_of_week'] >= 5).astype(int)
        self.df['is_peak_season'] = self.df['month'].isin([6, 7, 8, 12]).astype(int)
        
        # Cyclical encoding for month and day of week
        self.df['month_sin'] = np.sin(2 * np.pi * self.df['month'] / 12)
        self.df['month_cos'] = np.cos(2 * np.pi * self.df['month'] / 12)
        self.df['day_of_week_sin'] = np.sin(2 * np.pi * self.df['day_of_week'] / 7)
        self.df['day_of_week_cos'] = np.cos(2 * np.pi * self.df['day_of_week'] / 7)
        
        # Days since epoch (for trend)
        epoch = pd.Timestamp('2023-01-01')
        self.df['days_since_start'] = (self.df['timestamp'] - epoch).dt.days
        
        # Parse maintenance dates
        self.df['Last_Overhaul_Date'] = pd.to_datetime(self.df['Last Overhaul Date'], format='%m/%d/%Y', errors='coerce')
        self.df['Next_Maintenance_Due'] = pd.to_datetime(self.df['Next Maintenance Due'], format='%m/%d/%Y', errors='coerce')
        
        # Calculate days since/until maintenance
        self.df['days_since_overhaul'] = (self.df['timestamp'] - self.df['Last_Overhaul_Date']).dt.days
        self.df['days_until_maintenance'] = (self.df['Next_Maintenance_Due'] - self.df['timestamp']).dt.days
        
        print(f"✓ Created 18 time-based features")
        return self
    
    def create_lag_features(self, target_col='Expected Consumption', lags=[1, 2, 4, 8, 13]):
        """Create lag features for time series"""
        print("Creating lag features...")
        
        # Sort by part, serial, and timestamp
        self.df = self.df.sort_values(['Part Number (OEM)', 'Serial Number', 'timestamp'])
        
        # Create lag features for each part-serial combination
        for lag in lags:
            col_name = f'{target_col}_lag_{lag}'
            self.df[col_name] = self.df.groupby(['Part Number (OEM)', 'Serial Number'])[target_col].shift(lag)
        
        print(f"✓ Created {len(lags)} lag features")
        return self
    
    def create_rolling_features(self, target_col='Expected Consumption', windows=[4, 8, 13]):
        """Create rolling window statistics"""
        print("Creating rolling window features...")
        
        for window in windows:
            # Rolling mean
            col_mean = f'{target_col}_rolling_mean_{window}'
            self.df[col_mean] = self.df.groupby(['Part Number (OEM)', 'Serial Number'])[target_col].transform(
                lambda x: x.rolling(window=window, min_periods=1).mean()
            )
            
            # Rolling std
            col_std = f'{target_col}_rolling_std_{window}'
            self.df[col_std] = self.df.groupby(['Part Number (OEM)', 'Serial Number'])[target_col].transform(
                lambda x: x.rolling(window=window, min_periods=1).std()
            )
            
            # Rolling min/max
            col_min = f'{target_col}_rolling_min_{window}'
            self.df[col_min] = self.df.groupby(['Part Number (OEM)', 'Serial Number'])[target_col].transform(
                lambda x: x.rolling(window=window, min_periods=1).min()
            )
            
            col_max = f'{target_col}_rolling_max_{window}'
            self.df[col_max] = self.df.groupby(['Part Number (OEM)', 'Serial Number'])[target_col].transform(
                lambda x: x.rolling(window=window, min_periods=1).max()
            )
        
        print(f"✓ Created {len(windows) * 4} rolling window features")
        return self
    
    def encode_categorical_features(self):
        """Encode categorical variables"""
        print("Encoding categorical features...")
        
        # Label encoding for ordinal features
        ordinal_features = {
            'Part Criticality': ['Standard', 'Essential', 'Critical', 'AOG Critical'],
            'Maintenance Type (A/C/AOG)': ['A', 'C', 'AOG'],
            'Severity Badge': ['LOW', 'MEDIUM', 'HIGH', 'CRITICAL']
        }
        
        for feature, order in ordinal_features.items():
            if feature in self.df.columns:
                mapping = {val: idx for idx, val in enumerate(order)}
                self.df[f'{feature}_encoded'] = self.df[feature].map(mapping)
                self.df[f'{feature}_encoded'] = self.df[f'{feature}_encoded'].fillna(-1).astype(int)
        
        # One-hot encoding for nominal features
        nominal_features = ['Stock Status', 'Ownership Type', 'Maintenance Type', 'Condition']
        
        for feature in nominal_features:
            if feature in self.df.columns:
                dummies = pd.get_dummies(self.df[feature], prefix=feature, drop_first=True)
                self.df = pd.concat([self.df, dummies], axis=1)
        
        # Frequency encoding for high-cardinality features
        high_card_features = ['Part Number (OEM)', 'ATA Chapter', 'Site']
        
        for feature in high_card_features:
            if feature in self.df.columns:
                freq = self.df[feature].value_counts(normalize=True)
                self.df[f'{feature}_frequency'] = self.df[feature].map(freq)
        
        print(f"✓ Encoded categorical features")
        return self
    
    def create_interaction_features(self):
        """Create interaction features between important variables"""
        print("Creating interaction features...")
        
        # RUL-based interactions
        self.df['RUL_Health_interaction'] = self.df['RUL_hours'] * self.df['Health_Index']
        self.df['RUL_Failure_interaction'] = self.df['RUL_hours'] * self.df['Failure_Probability']
        
        # Stock-based interactions (REMOVED: Consumption-based - uses target variable!)
        self.df['Stock_Reorder_ratio'] = self.df['Quantity'] / (self.df['Reorder Point'] + 1)
        self.df['Reorder_urgency'] = (self.df['Reorder Point'] - self.df['Quantity']).clip(lower=0)
        self.df['Stock_MTBF_interaction'] = self.df['Quantity'] * self.df['MTBF Hours']
        
        # Criticality-based interactions (without target)
        self.df['RUL_Criticality'] = self.df['RUL_percentage'] * self.df['Part Criticality_encoded']
        self.df['Health_Criticality'] = self.df['Health_Index'] * self.df['Part Criticality_encoded']
        
        print(f"✓ Created 6 interaction features")
        return self
    
    def handle_missing_values(self):
        """Handle missing values in the dataset"""
        print("Handling missing values...")
        
        # Fill numeric columns with median
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            if self.df[col].isnull().sum() > 0:
                self.df[col].fillna(self.df[col].median(), inplace=True)
        
        print(f"✓ Handled missing values")
        return self
    
    def select_features_for_modeling(self):
        """Select final feature set for modeling"""
        print("Selecting features for modeling...")
        
        # Define feature groups (NO TARGET VARIABLE!)
        self.feature_columns = [
            # Numeric extracted features
            'RUL_hours', 'RUL_percentage', 'Health_Index', 'Failure_Probability', 
            'Anomaly_Score', 'Cost_USD', 'Data_Quality',
            
            # Original numeric features (REMOVED: Expected Consumption - it's the target!)
            'Quantity', 'Cycles Remaining', 'MTBF Hours',
            'Min Stock', 'Max Stock', 
            'Reorder Point', 'Reorder Quantity',
            
            # Time features
            'month', 'quarter', 'week_of_year', 'day_of_week', 'day_of_year',
            'is_weekend', 'is_peak_season', 'month_sin', 'month_cos',
            'day_of_week_sin', 'day_of_week_cos', 'days_since_start',
            'days_since_overhaul', 'days_until_maintenance',
            
            # Encoded categorical
            'Part Criticality_encoded', 'Maintenance Type (A/C/AOG)_encoded',
            'Severity Badge_encoded',
            
            # Frequency encoded
            'Part Number (OEM)_frequency', 'ATA Chapter_frequency', 'Site_frequency',
            
            # Interaction features (NO TARGET-BASED!)
            'RUL_Health_interaction', 'RUL_Failure_interaction',
            'Stock_Reorder_ratio', 'Reorder_urgency',
            'Stock_MTBF_interaction', 'RUL_Criticality', 'Health_Criticality'
        ]
        
        # Add lag features - REMOVED: causes data leakage with target variable
        # lag_cols = [col for col in self.df.columns if '_lag_' in col]
        # self.feature_columns.extend(lag_cols)
        
        # Add rolling features - REMOVED: causes data leakage with target variable  
        # rolling_cols = [col for col in self.df.columns if '_rolling_' in col]
        # self.feature_columns.extend(rolling_cols)
        
        # Add one-hot encoded features
        onehot_cols = [col for col in self.df.columns if any(
            col.startswith(f'{feat}_') for feat in ['Stock Status', 'Ownership Type', 'Maintenance Type', 'Condition']
        )]
        self.feature_columns.extend(onehot_cols)
        
        # Filter to only existing columns
        self.feature_columns = [col for col in self.feature_columns if col in self.df.columns]
        
        print(f"✓ Selected {len(self.feature_columns)} features for modeling")
        return self
    
    def prepare_for_training(self, target_col='Expected Consumption', test_size=0.2):
        """Prepare final datasets for training"""
        print("Preparing data for training...")
        
        # Remove rows with NaN in critical columns
        critical_cols = ['RUL_hours', 'Health_Index', 'Failure_Probability', target_col]
        self.df = self.df.dropna(subset=critical_cols)
        
        # Time-based split (important for time series)
        split_date = self.df['timestamp'].quantile(0.8)
        train_mask = self.df['timestamp'] <= split_date
        test_mask = self.df['timestamp'] > split_date
        
        train_df = self.df[train_mask].copy()
        test_df = self.df[test_mask].copy()
        
        print(f"✓ Training set: {len(train_df):,} samples")
        print(f"✓ Test set: {len(test_df):,} samples")
        print(f"✓ Features: {len(self.feature_columns)}")
        
        return train_df, test_df
    
    def run_pipeline(self):
        """Run the complete feature engineering pipeline"""
        print("="*80)
        print("FEATURE ENGINEERING PIPELINE")
        print("="*80)
        
        # Execute pipeline steps
        self.load_data()
        self.extract_numeric_features()
        self.create_time_features()
        # self.create_lag_features() # Optimized: Unused in final model
        # self.create_rolling_features() # Optimized: Unused in final model
        self.encode_categorical_features()
        self.create_interaction_features()
        self.handle_missing_values()
        self.select_features_for_modeling()
        
        # Prepare training data
        train_df, test_df = self.prepare_for_training()
        
        print("\n" + "="*80)
        print("FEATURE ENGINEERING COMPLETE!")
        print("="*80)
        print(f"\nTotal features created: {len(self.feature_columns)}")
        print("Ready for model training!")
        print("="*80)
        
        return train_df, test_df, self.feature_columns

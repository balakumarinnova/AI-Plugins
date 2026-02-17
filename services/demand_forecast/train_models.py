"""
Train Models - Execute the complete training pipeline
Run this script to process data and train all models
"""

import os
import sys

# Resolve paths relative to this script's directory (not CWD)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from data_processor import DataProcessor
from model_trainer import ModelTrainer

def main():
    """Execute the complete training pipeline"""
    
    # Configuration - paths relative to script location
    data_path = os.path.join(BASE_DIR, 'data', 'raw', 'master_data_dummy.csv')
    models_dir = os.path.join(BASE_DIR, 'models')
    processed_dir = os.path.join(BASE_DIR, 'data', 'processed')
    
    print("="*80)
    print("DEMAND FORECAST - TRAINING PIPELINE")
    print("="*80)
    print(f"\nData: {data_path}")
    print(f"Models will be saved to: {models_dir}")
    print("\n" + "="*80)
    
    # Step 1: Process data and engineer features
    print("\nSTEP 1: DATA PROCESSING & FEATURE ENGINEERING")
    print("="*80)
    
    processor = DataProcessor(data_path)
    train_df, test_df, feature_cols = processor.run_pipeline()
    
    # Save processed data
    os.makedirs(processed_dir, exist_ok=True)
    train_df.to_csv(os.path.join(processed_dir, 'train_data.csv'), index=False)
    test_df.to_csv(os.path.join(processed_dir, 'test_data.csv'), index=False)
    print(f"\n✓ Processed data saved to: {processed_dir}")
    
    # Step 2: Train all models
    print("\n\nSTEP 2: MODEL TRAINING")
    print("="*80)
    
    trainer = ModelTrainer(models_dir)
    best_model, results = trainer.train_all_models(train_df, test_df, feature_cols)
    
    # Step 3: Summary
    print("\n\nTRAINING SUMMARY")
    print("="*80)
    print("\nModel Performance Comparison:")
    print("-"*80)
    print(f"{'Model':<15} {'RMSE':<10} {'MAE':<10} {'R2':<10}")
    print("-"*80)
    
    for model_name, metrics in sorted(results.items(), key=lambda x: x[1]['RMSE']):
        print(f"{model_name:<15} {metrics['RMSE']:<10.4f} {metrics['MAE']:<10.4f} {metrics.get('R2', 0):<10.4f}")
    
    print("-"*80)
    print(f"\n✓ Best Model: {best_model}")
    print(f"✓ All models saved to: {models_dir}")
    print("\n" + "="*80)
    print("TRAINING COMPLETE! Ready to use the plugin.")
    print("="*80)


if __name__ == "__main__":
    main()

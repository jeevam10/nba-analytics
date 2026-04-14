"""
Enhanced Training Script with Advanced Models and Feature Engineering
"""
import pandas as pd
import numpy as np
import sys
import os

# Add parent directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(os.path.dirname(current_dir))
sys.path.insert(0, parent_dir)
sys.path.insert(0, os.path.join(parent_dir, 'src'))

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import joblib

# Import feature engineering
from data_processing.feature_engineering import engineer_all_features, get_feature_list

# Import advanced models
from models.advanced_models import train_all_models, save_models

def load_data(file_path='regular.csv'):
    """Load and preprocess the dataset"""
    print("Loading dataset...")
    # Try multiple possible paths
    possible_paths = [
        file_path,
        os.path.join(parent_dir, file_path),
        os.path.join(os.path.dirname(parent_dir), file_path)
    ]
    
    df = None
    for path in possible_paths:
        if os.path.exists(path):
            try:
                df = pd.read_csv(path, delimiter=';')
                print(f"Dataset '{path}' loaded successfully!")
                break
            except UnicodeDecodeError:
                print("UTF-8 encoding failed, trying ISO-8859-1 encoding...")
                df = pd.read_csv(path, delimiter=';', encoding='ISO-8859-1')
                print(f"Dataset '{path}' loaded successfully with ISO-8859-1 encoding!")
                break
    
    if df is None:
        raise FileNotFoundError(f"Could not find dataset file. Tried: {possible_paths}")
    
    # Clean column names
    df.columns = df.columns.str.strip()
    
    return df


def prepare_features(df):
    """Prepare features with advanced engineering"""
    print("Engineering features...")
    
    # Start with base features
    base_features = ['FG', 'AST', 'TRB', '3P%', 'FT%', 'STL', 'BLK', 'TOV', 'PF']
    base_features = [col for col in base_features if col in df.columns]
    
    # Apply feature engineering
    df_engineered = engineer_all_features(df)
    
    # Select features for modeling
    feature_list = get_feature_list()
    available_features = [f for f in feature_list if f in df_engineered.columns]
    
    # Fallback to base features if advanced features not available
    if len(available_features) < len(base_features):
        available_features = base_features
    
    # Ensure PTS is available
    if 'PTS' not in df_engineered.columns:
        raise ValueError("PTS column not found in dataset")
    
    # Select features and target
    model_features = available_features + ['PTS']
    df_model = df_engineered[model_features].dropna()
    
    print(f"Using {len(available_features)} features for modeling")
    print(f"Features: {available_features}")
    
    return df_model, available_features


def main():
    """Main training function"""
    # Load data
    df = load_data('regular.csv')
    
    # Prepare features
    df_model, feature_names = prepare_features(df)
    
    # Separate features and target
    X = df_model.drop('PTS', axis=1)
    y = df_model['PTS']
    
    print(f"\nDataset shape: {X.shape}")
    print(f"Target range: {y.min():.1f} - {y.max():.1f}")
    
    # Train-test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    # Scaling
    print("\nScaling features...")
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Train all models
    print("\n" + "="*50)
    print("Training Advanced ML Models")
    print("="*50 + "\n")
    
    results, models_dict = train_all_models(
        X_train_scaled, y_train,
        X_test_scaled, y_test,
        feature_names
    )
    
    # Print results
    print("\n" + "="*50)
    print("Model Performance Results")
    print("="*50)
    print(f"{'Model':<20} {'RMSE':<10} {'MAE':<10} {'R²':<10}")
    print("-"*50)
    
    for model_name, metrics in results.items():
        print(f"{model_name:<20} {metrics['rmse']:<10.3f} {metrics['mae']:<10.3f} {metrics['r2']:<10.3f}")
    
    # Find best model
    best_model_name = max(results.keys(), key=lambda x: results[x]['r2'])
    best_r2 = results[best_model_name]['r2']
    
    print("\n" + "="*50)
    print(f"Best Model: {best_model_name} (R² = {best_r2:.3f})")
    print("="*50)
    
    # Save models and scaler
    print("\nSaving models...")
    os.makedirs('data/models', exist_ok=True)
    save_models(models_dict, 'data/models/')
    
    # Save scaler and feature names
    joblib.dump(scaler, 'data/models/scaler.pkl')
    joblib.dump(feature_names, 'data/models/feature_names.pkl')
    
    # Save best model separately for easy access
    if best_model_name == 'Ensemble':
        joblib.dump(models_dict['ensemble'], 'data/models/best_model.pkl')
    else:
        model_key = {'Random Forest': 'rf', 'XGBoost': 'xgb', 
                     'LightGBM': 'lgbm', 'Neural Network': 'nn'}[best_model_name]
        joblib.dump(models_dict[model_key], 'data/models/best_model.pkl')
    
    print("\nTraining complete! Models saved to data/models/")
    
    return results, models_dict, scaler, feature_names


if __name__ == '__main__':
    results, models, scaler, features = main()


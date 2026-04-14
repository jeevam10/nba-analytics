"""
Configuration file for NBA Analytics System
"""
import os

# Data paths
DATA_DIR = 'data'
RAW_DATA_DIR = os.path.join(DATA_DIR, 'raw')
PROCESSED_DATA_DIR = os.path.join(DATA_DIR, 'processed')
MODELS_DIR = os.path.join(DATA_DIR, 'models')

# Dataset file
DATASET_FILE = 'regular.csv'

# API Configuration
API_HOST = '0.0.0.0'
API_PORT = 5000
API_DEBUG = True

# Dashboard Configuration
DASHBOARD_HOST = '127.0.0.1'
DASHBOARD_PORT = 8050
DASHBOARD_DEBUG = True

# Model Configuration
DEFAULT_MODEL = 'best'
MODEL_TYPES = ['linear', 'rf', 'xgb', 'lgbm', 'nn', 'ensemble', 'best']

# Feature Configuration
BASE_FEATURES = ['FG', 'AST', 'TRB', '3P%', 'FT%', 'STL', 'BLK', 'TOV', 'PF']
TARGET_FEATURE = 'PTS'

# Training Configuration
TEST_SIZE = 0.2
RANDOM_STATE = 42

# Model Hyperparameters
RANDOM_FOREST_PARAMS = {
    'n_estimators': 200,
    'max_depth': 25,
    'random_state': RANDOM_STATE
}

XGBOOST_PARAMS = {
    'n_estimators': 200,
    'max_depth': 6,
    'learning_rate': 0.05,
    'random_state': RANDOM_STATE
}

LIGHTGBM_PARAMS = {
    'n_estimators': 200,
    'max_depth': 6,
    'learning_rate': 0.05,
    'random_state': RANDOM_STATE
}

NEURAL_NETWORK_PARAMS = {
    'hidden_layers': [128, 64, 32],
    'learning_rate': 0.001,
    'epochs': 50,
    'batch_size': 32
}

# Create directories if they don't exist
for directory in [DATA_DIR, RAW_DATA_DIR, PROCESSED_DATA_DIR, MODELS_DIR]:
    os.makedirs(directory, exist_ok=True)


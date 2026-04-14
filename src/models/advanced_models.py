"""
Advanced ML Models for NBA Performance Prediction
Includes Random Forest, XGBoost, LightGBM, Neural Networks, and Ensemble
"""
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor, VotingRegressor
from sklearn.model_selection import cross_val_score, GridSearchCV
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import xgboost as xgb
import lightgbm as lgb
import joblib
import warnings
warnings.filterwarnings('ignore')

# Try to import TensorFlow (optional)
try:
    import tensorflow as tf
    from tensorflow import keras
    from tensorflow.keras import layers
    TENSORFLOW_AVAILABLE = True
except ImportError:
    TENSORFLOW_AVAILABLE = False
    print("Warning: TensorFlow not available. Neural Network model will be skipped.")


class RandomForestModel:
    """Random Forest Regressor for NBA predictions"""
    
    def __init__(self, n_estimators=100, max_depth=20, random_state=42):
        self.model = RandomForestRegressor(
            n_estimators=n_estimators,
            max_depth=max_depth,
            random_state=random_state,
            n_jobs=-1
        )
        self.name = "Random Forest"
    
    def train(self, X_train, y_train, X_val=None, y_val=None):
        """Train the model"""
        self.model.fit(X_train, y_train)
        return self
    
    def predict(self, X):
        """Make predictions"""
        return self.model.predict(X)
    
    def get_feature_importance(self):
        """Get feature importance"""
        return self.model.feature_importances_


class XGBoostModel:
    """XGBoost Regressor for NBA predictions"""
    
    def __init__(self, n_estimators=100, max_depth=6, learning_rate=0.1, random_state=42):
        self.model = xgb.XGBRegressor(
            n_estimators=n_estimators,
            max_depth=max_depth,
            learning_rate=learning_rate,
            random_state=random_state,
            n_jobs=-1
        )
        self.name = "XGBoost"
    
    def train(self, X_train, y_train, X_val=None, y_val=None):
        """Train the model"""
        if X_val is not None and y_val is not None:
            self.model.fit(
                X_train, y_train,
                eval_set=[(X_val, y_val)],
                verbose=False
            )
        else:
            self.model.fit(X_train, y_train)
        return self
    
    def predict(self, X):
        """Make predictions"""
        return self.model.predict(X)
    
    def get_feature_importance(self):
        """Get feature importance"""
        return self.model.feature_importances_


class LightGBMModel:
    """LightGBM Regressor for NBA predictions"""
    
    def __init__(self, n_estimators=100, max_depth=6, learning_rate=0.1, random_state=42):
        self.model = lgb.LGBMRegressor(
            n_estimators=n_estimators,
            max_depth=max_depth,
            learning_rate=learning_rate,
            random_state=random_state,
            n_jobs=-1,
            verbose=-1
        )
        self.name = "LightGBM"
    
    def train(self, X_train, y_train, X_val=None, y_val=None):
        """Train the model"""
        if X_val is not None and y_val is not None:
            self.model.fit(
                X_train, y_train,
                eval_set=[(X_val, y_val)],
                callbacks=[lgb.early_stopping(stopping_rounds=10), lgb.log_evaluation(0)]
            )
        else:
            self.model.fit(X_train, y_train)
        return self
    
    def predict(self, X):
        """Make predictions"""
        return self.model.predict(X)
    
    def get_feature_importance(self):
        """Get feature importance"""
        return self.model.feature_importances_


class NeuralNetworkModel:
    """Neural Network for NBA predictions"""
    
    def __init__(self, input_dim, hidden_layers=[64, 32, 16], learning_rate=0.001):
        if not TENSORFLOW_AVAILABLE:
            raise ImportError("TensorFlow is not available. Cannot create Neural Network model.")
        self.input_dim = input_dim
        self.model = self._build_model(input_dim, hidden_layers, learning_rate)
        self.name = "Neural Network"
    
    def _build_model(self, input_dim, hidden_layers, learning_rate):
        """Build neural network architecture"""
        model = keras.Sequential()
        
        # Input layer
        model.add(layers.Dense(hidden_layers[0], activation='relu', input_dim=input_dim))
        model.add(layers.Dropout(0.2))
        
        # Hidden layers
        for units in hidden_layers[1:]:
            model.add(layers.Dense(units, activation='relu'))
            model.add(layers.Dropout(0.2))
        
        # Output layer
        model.add(layers.Dense(1, activation='linear'))
        
        # Compile model
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=learning_rate),
            loss='mse',
            metrics=['mae']
        )
        
        return model
    
    def train(self, X_train, y_train, X_val=None, y_val=None, epochs=100, batch_size=32):
        """Train the model"""
        if X_val is not None and y_val is not None:
            validation_data = (X_val, y_val)
        else:
            validation_data = None
        
        self.model.fit(
            X_train, y_train,
            validation_data=validation_data,
            epochs=epochs,
            batch_size=batch_size,
            verbose=0
        )
        return self
    
    def predict(self, X):
        """Make predictions"""
        return self.model.predict(X, verbose=0).flatten()
    
    def get_feature_importance(self):
        """Neural networks don't have direct feature importance"""
        return None


class EnsembleModel:
    """Ensemble model combining multiple algorithms"""
    
    def __init__(self, models, weights=None):
        self.models = models
        self.weights = weights if weights else [1.0 / len(models)] * len(models)
        self.name = "Ensemble"
    
    def train(self, X_train, y_train, X_val=None, y_val=None):
        """Train all models in the ensemble"""
        for model in self.models:
            model.train(X_train, y_train, X_val, y_val)
        return self
    
    def predict(self, X):
        """Make ensemble predictions (weighted average)"""
        predictions = []
        for model, weight in zip(self.models, self.weights):
            pred = model.predict(X)
            predictions.append(pred * weight)
        
        return np.sum(predictions, axis=0)
    
    def get_feature_importance(self):
        """Average feature importance across models"""
        importances = []
        for model in self.models:
            imp = model.get_feature_importance()
            if imp is not None:
                importances.append(imp)
        
        if importances:
            return np.mean(importances, axis=0)
        return None


def train_all_models(X_train, y_train, X_test, y_test, feature_names):
    """
    Train all models and return results
    """
    results = {}
    models_dict = {}
    
    # Initialize models
    rf_model = RandomForestModel(n_estimators=200, max_depth=25)
    xgb_model = XGBoostModel(n_estimators=200, max_depth=6, learning_rate=0.05)
    lgbm_model = LightGBMModel(n_estimators=200, max_depth=6, learning_rate=0.05)
    
    # Train individual models
    print("Training Random Forest...")
    rf_model.train(X_train, y_train, X_test, y_test)
    rf_pred = rf_model.predict(X_test)
    results['Random Forest'] = {
        'model': rf_model,
        'rmse': np.sqrt(mean_squared_error(y_test, rf_pred)),
        'mae': mean_absolute_error(y_test, rf_pred),
        'r2': r2_score(y_test, rf_pred)
    }
    models_dict['rf'] = rf_model
    
    print("Training XGBoost...")
    xgb_model.train(X_train, y_train, X_test, y_test)
    xgb_pred = xgb_model.predict(X_test)
    results['XGBoost'] = {
        'model': xgb_model,
        'rmse': np.sqrt(mean_squared_error(y_test, xgb_pred)),
        'mae': mean_absolute_error(y_test, xgb_pred),
        'r2': r2_score(y_test, xgb_pred)
    }
    models_dict['xgb'] = xgb_model
    
    print("Training LightGBM...")
    lgbm_model.train(X_train, y_train, X_test, y_test)
    lgbm_pred = lgbm_model.predict(X_test)
    results['LightGBM'] = {
        'model': lgbm_model,
        'rmse': np.sqrt(mean_squared_error(y_test, lgbm_pred)),
        'mae': mean_absolute_error(y_test, lgbm_pred),
        'r2': r2_score(y_test, lgbm_pred)
    }
    models_dict['lgbm'] = lgbm_model
    
    # Train Neural Network if available
    ensemble_models = [rf_model, xgb_model, lgbm_model]
    if TENSORFLOW_AVAILABLE:
        print("Training Neural Network...")
        try:
            nn_model = NeuralNetworkModel(input_dim=X_train.shape[1], hidden_layers=[128, 64, 32])
            nn_model.train(X_train, y_train, X_test, y_test, epochs=50, batch_size=32)
            nn_pred = nn_model.predict(X_test)
            results['Neural Network'] = {
                'model': nn_model,
                'rmse': np.sqrt(mean_squared_error(y_test, nn_pred)),
                'mae': mean_absolute_error(y_test, nn_pred),
                'r2': r2_score(y_test, nn_pred)
            }
            models_dict['nn'] = nn_model
            ensemble_models.append(nn_model)
        except Exception as e:
            print(f"Neural Network training failed: {e}")
    else:
        print("Skipping Neural Network (TensorFlow not available)")
    
    # Create ensemble (weighted by R² score)
    r2_scores = [results[model]['r2'] for model in results.keys()]
    weights = np.array(r2_scores) / np.sum(r2_scores)
    
    ensemble = EnsembleModel(
        models=ensemble_models,
        weights=weights.tolist()
    )
    ensemble.train(X_train, y_train, X_test, y_test)
    ensemble_pred = ensemble.predict(X_test)
    
    results['Ensemble'] = {
        'model': ensemble,
        'rmse': np.sqrt(mean_squared_error(y_test, ensemble_pred)),
        'mae': mean_absolute_error(y_test, ensemble_pred),
        'r2': r2_score(y_test, ensemble_pred)
    }
    models_dict['ensemble'] = ensemble
    
    return results, models_dict


def save_models(models_dict, filepath='data/models/'):
    """Save all trained models"""
    import os
    os.makedirs(filepath, exist_ok=True)
    
    for name, model in models_dict.items():
        if name == 'nn':
            # Save neural network separately
            model.model.save(f'{filepath}nn_model.h5')
        else:
            joblib.dump(model, f'{filepath}{name}_model.pkl')
    
    print(f"Models saved to {filepath}")


def load_models(filepath='data/models/'):
    """Load all trained models"""
    models_dict = {}
    
    # Load sklearn models
    for name in ['rf', 'xgb', 'lgbm', 'ensemble']:
        try:
            models_dict[name] = joblib.load(f'{filepath}{name}_model.pkl')
        except:
            pass
    
    # Load neural network if TensorFlow is available
    if TENSORFLOW_AVAILABLE:
        try:
            nn_model = NeuralNetworkModel(input_dim=9)  # Adjust based on your features
            nn_model.model = keras.models.load_model(f'{filepath}nn_model.h5')
            models_dict['nn'] = nn_model
        except:
            pass
    
    return models_dict


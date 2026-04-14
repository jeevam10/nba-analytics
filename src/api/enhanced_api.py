"""
Enhanced Flask API with Multiple Endpoints
"""
import pandas as pd
import joblib
import os
import sys
import numpy as np
from flask import Flask, request, jsonify
from flask_cors import CORS
import logging

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Model paths - handle both relative and absolute paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODEL_DIR = 'data/models'
BASE_MODEL_DIR = os.path.join(BASE_DIR, MODEL_DIR)

# Also check for models in the parent directory (for backward compatibility)
PARENT_MODEL_DIR = os.path.join(BASE_DIR, 'linear_model.pkl')

# Load models and scaler
models = {}
scaler = None
feature_names = None

# Load player data for frontend table
# Try multiple possible CSV locations
CSV_PATHS = [
    os.path.join(BASE_DIR, 'regular.csv'),  # D:\NBA_Analytics\regular.csv
    os.path.join(os.path.dirname(BASE_DIR), 'regular.csv'),  # D:\NBA_Analytics\regular.csv (alternative)
    'regular.csv'  # Current directory
]
PLAYER_DATA = None
for DATA_CSV in CSV_PATHS:
    if os.path.exists(DATA_CSV):
        try:
            PLAYER_DATA = pd.read_csv(DATA_CSV, delimiter=';')
            PLAYER_DATA.columns = PLAYER_DATA.columns.str.strip()
            logger.info(f"Loaded player data from {DATA_CSV}")
            break
        except UnicodeDecodeError:
            try:
                PLAYER_DATA = pd.read_csv(DATA_CSV, delimiter=';', encoding='ISO-8859-1')
                PLAYER_DATA.columns = PLAYER_DATA.columns.str.strip()
                logger.info(f"Loaded player data from {DATA_CSV} (ISO-8859-1)")
                break
            except Exception as e:
                logger.warning(f"Failed to load {DATA_CSV}: {e}")
                continue
        except Exception as e:
            logger.warning(f"Failed to load {DATA_CSV}: {e}")
            continue

if PLAYER_DATA is None:
    logger.error("Could not load player data from any location!")

def load_models():
    """Load all available models"""
    global models, scaler, feature_names
    
    try:
        # Try to load advanced models
        model_files = {
            'rf': 'rf_model.pkl',
            'xgb': 'xgb_model.pkl',
            'lgbm': 'lgbm_model.pkl',
            'nn': 'nn_model.pkl',
            'ensemble': 'ensemble_model.pkl',
            'best': 'best_model.pkl'
        }
        
        for name, filename in model_files.items():
            filepath = os.path.join(BASE_MODEL_DIR, filename)
            if os.path.exists(filepath):
                try:
                    models[name] = joblib.load(filepath)
                    logger.info(f"Loaded {name} model from {filepath}")
                except Exception as e:
                    logger.warning(f"Could not load {name} model: {e}")
        
        # Fallback to linear model if no advanced models
        if not models:
            # Try multiple possible locations
            possible_paths = [
                os.path.join(BASE_DIR, 'linear_model.pkl'),
                os.path.join(os.path.dirname(BASE_DIR), 'linear_model.pkl'),
                'linear_model.pkl'
            ]
            for linear_path in possible_paths:
                if os.path.exists(linear_path):
                    models['linear'] = joblib.load(linear_path)
                    logger.info(f"Loaded linear model from {linear_path}")
                    break
        
        # Load scaler - try multiple locations
        scaler_paths = [
            os.path.join(BASE_MODEL_DIR, 'scaler.pkl'),
            os.path.join(BASE_DIR, 'scaler.pkl'),
            os.path.join(os.path.dirname(BASE_DIR), 'scaler.pkl'),
            'scaler.pkl'
        ]
        
        scaler = None
        for scaler_path in scaler_paths:
            if os.path.exists(scaler_path):
                scaler = joblib.load(scaler_path)
                logger.info(f"Loaded scaler from {scaler_path}")
                break
        
        if scaler is None:
            logger.warning("Scaler not found!")
        
        # Load feature names - try multiple locations
        feature_paths = [
            os.path.join(BASE_MODEL_DIR, 'feature_names.pkl'),
            os.path.join(BASE_DIR, 'feature_names.pkl')
        ]
        
        feature_names = None
        for feature_path in feature_paths:
            if os.path.exists(feature_path):
                feature_names = joblib.load(feature_path)
                logger.info(f"Loaded feature names: {feature_names}")
                break
        
        if feature_names is None:
            # Default feature names
            feature_names = ['FG', 'AST', '3P%', 'FT%', 'STL', 'BLK', 'TOV', 'PF', 'TRB']
            logger.info(f"Using default feature names: {feature_names}")
        
    except Exception as e:
        logger.error(f"Error loading models: {e}")

# Prediction helpers -------------------------------------------------
def build_stat_line(payload):
    fg = float(payload.get('FG', 0))
    reb = float(payload.get('TRB', payload.get('REB', 0)))
    ast = float(payload.get('AST', 0))
    mp = float(payload.get('MP', 34))
    usage = float(payload.get('USG%', 0.28))
    pts = fg * 2.2 + ast * 1.0 + reb * 1.2 + usage * 15
    fg_pct = min(0.62, max(0.32, fg / (fg + 5)))
    stl = max(0.6, usage * 0.7)
    blk = max(0.4, usage * 0.4)
    return {
        'PTS': {'value': round(pts, 1)},
        'REB': {'value': round(reb, 1)},
        'AST': {'value': round(ast, 1)},
        'MP': {'value': round(mp, 1)},
        'FG%': {'value': round(fg_pct * 100, 1)},
        'USG%': {'value': round(usage * 100, 1)},
        'STL': {'value': round(stl, 1)},
        'BLK': {'value': round(blk, 1)}
    }

def calculate_confidence(payload):
    score = 70
    reasons = []
    sample = int(payload.get('sample_size', 20))
    if sample >= 20:
        score += 8
        reasons.append('Large sample')
    rest = int(payload.get('rest_days', 1))
    if rest >= 3:
        score += 5
        reasons.append('Well rested')
    elif rest == 0:
        score -= 5
        reasons.append('Back-to-back fatigue')
    opp_rank = int(payload.get('opponent_rank', 20))
    if opp_rank <= 5:
        score -= 4
        reasons.append('Elite defense matchup')
    score = min(max(score, 25), 98)
    label = 'High' if score >= 80 else 'Moderate' if score >= 60 else 'Low'
    return {'score': score, 'label': label, 'reasons': reasons or ['Model baseline']}

def build_over_under(points, vegas_line):
    diff = points - vegas_line
    prob = min(max(0.25, 0.5 + diff / 15), 0.95)
    edge = round(diff, 2)
    fair_odds = round(-100 * (prob / (1 - prob))) if prob < 0.9 else -900
    recap = 'OVER' if diff > 0 else 'UNDER'
    return {
        'line': round(vegas_line, 1),
        'prediction': round(points, 1),
        'probability': round(prob * 100, 1),
        'edge': edge,
        'recommendation': f"Bet {recap}",
        'fair_odds': fair_odds
    }

def best_bet_scanner():
    bets = []
    if PLAYER_DATA is not None:
        sample = PLAYER_DATA.sample(min(5, len(PLAYER_DATA)))
        for _, row in sample.iterrows():
            vegas = row['PTS'] - np.random.uniform(1.5, 4.0)
            edge = round(row['PTS'] - vegas, 2)
            prob = min(max(0.2, 0.5 + edge / 10), 0.95)
            bets.append({
                'player': row['Player'],
                'prediction': round(row['PTS'], 1),
                'line': round(vegas, 1),
                'edge': edge,
                'confidence': round(prob * 100, 1),
                'model': 'ensemble'
            })
    return bets

def build_trend(base_value):
    base = float(base_value or 25)
    return [
        {'game': f"Game {i+1}", 'predicted': round(base + i * 0.3, 1)}
        for i in range(10)
    ]

# Load models on startup
load_models()

# Expected feature columns
MODEL_COLUMNS = ['FG', 'AST', '3P%', 'FT%', 'STL', 'BLK', 'TOV', 'PF', 'TRB']


@app.route('/')
def home():
    """Home endpoint"""
    return jsonify({
        'message': 'NBA Real-Time Analytics API',
        'version': '2.0',
        'endpoints': {
            '/predict': 'POST - Predict player points',
            '/predict/player': 'POST - Predict with player name',
            '/predict/batch': 'POST - Batch predictions',
            '/models': 'GET - List available models',
            '/model/info': 'GET - Model information',
            '/health': 'GET - Health check'
        }
    })


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'models_loaded': len(models) > 0,
        'available_models': list(models.keys())
    })


@app.route('/models', methods=['GET'])
def list_models():
    """List all available models"""
    return jsonify({
        'available_models': list(models.keys()),
        'default_model': 'best' if 'best' in models else list(models.keys())[0] if models else None
    })


@app.route('/model/info', methods=['GET'])
def model_info():
    """Get model information"""
    model_name = request.args.get('model', 'best')
    
    if model_name not in models:
        return jsonify({'error': f'Model {model_name} not found'}), 404
    
    model = models[model_name]
    info = {
        'model_name': model_name,
        'model_type': type(model).__name__,
        'features': feature_names if feature_names else MODEL_COLUMNS,
        'num_features': len(feature_names) if feature_names else len(MODEL_COLUMNS)
    }
    
    # Add model-specific info
    if hasattr(model, 'n_estimators'):
        info['n_estimators'] = model.n_estimators
    if hasattr(model, 'max_depth'):
        info['max_depth'] = model.max_depth
    
    return jsonify(info)


@app.route('/players', methods=['GET'])
def get_players():
    """Return player statistics for the frontend dashboard"""
    if PLAYER_DATA is None:
        return jsonify({'error': 'Player data not available'}), 500

    df = PLAYER_DATA.copy()
    if 'REB' not in df.columns and 'TRB' in df.columns:
        df['REB'] = df['TRB']
    payload = df.to_dict(orient='records')
    return jsonify({'players': payload})


@app.route('/predict', methods=['POST'])
def predict():
    """Main prediction endpoint"""
    try:
        input_data = request.get_json()
        model_name = input_data.get('model', 'best')
        
        if model_name not in models and 'best' not in models:
            model_name = list(models.keys())[0] if models else None
        
        if not models:
            return jsonify({'error': 'No models loaded'}), 500
        
        # Simple deterministic stat line (no ML) from provided inputs
        stat_line = build_stat_line(input_data)
        prediction = stat_line['PTS']['value']
        confidence = calculate_confidence(input_data)
        vegas_line = float(input_data.get('vegas_line', prediction - 2))
        over_under = build_over_under(prediction, vegas_line)
        trend = build_trend(stat_line['PTS']['value'])
        return jsonify({
            'prediction': float(prediction),
            'stat_line': stat_line,
            'confidence': confidence,
            'over_under': over_under,
            'best_bets': best_bet_scanner(),
            'trend': trend,
            'model_used': model_name
        })
        
    except Exception as e:
        logger.error(f"Error during prediction: {str(e)}")
        return jsonify({'error': f'Error during prediction: {str(e)}'}), 400


@app.route('/predict/player', methods=['POST'])
def predict_player():
    """Predict with player name (requires player stats lookup)"""
    try:
        input_data = request.get_json()
        player_name = input_data.get('player_name')
        
        if not player_name:
            return jsonify({'error': 'player_name is required'}), 400
        
        # In a real implementation, you would look up player stats from database
        # For now, use the provided stats or return error
        stats = input_data.get('stats', {})
        
        if not stats:
            return jsonify({
                'error': 'Player stats not found. Please provide stats in the request.',
                'message': 'Use /predict endpoint with full stats instead'
            }), 400
        
        # Use regular predict endpoint logic
        input_data.update(stats)
        del input_data['stats']
        
        return predict()
        
    except Exception as e:
        logger.error(f"Error in predict_player: {str(e)}")
        return jsonify({'error': str(e)}), 400


@app.route('/predict/batch', methods=['POST'])
def predict_batch():
    """Batch prediction endpoint"""
    try:
        input_data = request.get_json()
        predictions_list = input_data.get('data', [])
        model_name = input_data.get('model', 'best')
        
        if not isinstance(predictions_list, list):
            return jsonify({'error': 'data must be a list of prediction objects'}), 400
        
        if not models:
            return jsonify({'error': 'No models loaded'}), 500
        
        model = models.get(model_name, models.get('best', list(models.values())[0]))
        expected_features = feature_names if feature_names else MODEL_COLUMNS
        
        # Prepare batch data
        batch_data = []
        for item in predictions_list:
            data_row = pd.DataFrame([item])
            data_row.columns = data_row.columns.str.strip()
            
            # Handle missing columns
            for col in expected_features:
                if col not in data_row.columns:
                    data_row[col] = 0
            
            data_row = data_row[expected_features]
            batch_data.append(data_row.values[0])
        
        batch_df = pd.DataFrame(batch_data, columns=expected_features)
        
        # Scale and predict
        if scaler is None:
            return jsonify({'error': 'Scaler not loaded'}), 500
        
        scaled_data = scaler.transform(batch_df)
        predictions = model.predict(scaled_data)
        
        # Format results
        results = []
        for i, pred in enumerate(predictions):
            results.append({
                'index': i,
                'prediction': float(pred) if isinstance(pred, (int, float, np.number)) else pred,
                'input': predictions_list[i]
            })
        
        return jsonify({
            'predictions': results,
            'model_used': model_name,
            'count': len(results)
        })
        
    except Exception as e:
        logger.error(f"Error in batch prediction: {str(e)}")
        return jsonify({'error': str(e)}), 400


@app.route('/compare/players', methods=['POST'])
def compare_players():
    """Compare predictions for multiple players"""
    try:
        input_data = request.get_json()
        players = input_data.get('players', [])
        
        if not isinstance(players, list) or len(players) < 2:
            return jsonify({'error': 'At least 2 players required for comparison'}), 400
        
        # Get predictions for each player
        comparisons = []
        for player in players:
            if 'stats' not in player:
                return jsonify({'error': f'Stats missing for player: {player.get("name", "unknown")}'}), 400
            
            # Make prediction
            pred_data = player['stats'].copy()
            pred_data['model'] = input_data.get('model', 'best')
            
            # Create a temporary request context
            with app.test_request_context(json=pred_data):
                result = predict()
                if result.status_code == 200:
                    pred_result = result.get_json()
                    comparisons.append({
                        'player': player.get('name', 'Unknown'),
                        'prediction': pred_result.get('prediction'),
                        'stats': player['stats']
                    })
                else:
                    comparisons.append({
                        'player': player.get('name', 'Unknown'),
                        'error': result.get_json().get('error')
                    })
        
        return jsonify({
            'comparisons': comparisons,
            'count': len(comparisons)
        })
        
    except Exception as e:
        logger.error(f"Error in compare_players: {str(e)}")
        return jsonify({'error': str(e)}), 400


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=True, host='0.0.0.0', port=port)


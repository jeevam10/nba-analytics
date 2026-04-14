# NBA Real-Time Sports Analytics System

An advanced AI-powered system for predicting NBA player performance using machine learning and real-time analytics.

## Features

### 🎯 Core Capabilities
- **Multiple ML Models**: Linear Regression, Random Forest, XGBoost, LightGBM, Neural Networks, and Ensemble
- **Advanced Feature Engineering**: eFG%, TAR, PER, TS%, Usage Rate, and more
- **Real-Time Predictions**: Flask API with multiple endpoints
- **Interactive Dashboard**: Modern Dash-based UI with advanced visualizations
- **Player Comparison**: Side-by-side statistical analysis
- **Performance Analytics**: Comprehensive performance metrics and trends

### 📊 Dashboard Features
- **Overview Tab**: Summary statistics, top performers, correlation analysis
- **Player Analysis**: Individual player statistics with radar charts
- **Player Comparison**: Head-to-head comparisons with visualizations
- **Performance Prediction**: AI-powered prediction interface
- **Advanced Analytics**: Multi-dimensional analysis and scatter plots

## Project Structure

```
NBA/
├── src/
│   ├── models/
│   │   ├── advanced_models.py      # ML model implementations
│   │   └── train_advanced_models.py # Training script
│   ├── api/
│   │   └── enhanced_api.py          # Enhanced Flask API
│   ├── data_processing/
│   │   └── feature_engineering.py   # Feature engineering functions
│   └── utils/
├── data/
│   ├── raw/                         # Raw data files
│   ├── processed/                   # Processed data
│   └── models/                      # Saved models
├── app.py                           # Dash dashboard
├── api.py                           # Basic Flask API
├── nba_dataset_creation.py          # Original training script
├── requirements.txt                 # Python dependencies
└── README.md                        # This file
```

## Installation

1. **Clone or navigate to the project directory**
```bash
cd NBA
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Prepare your data**
   - Place your NBA dataset as `regular.csv` in the NBA directory
   - Ensure the CSV uses semicolon (`;`) as delimiter

## Usage

### 1. Train Advanced Models

Train all ML models with advanced feature engineering:

```bash
python src/models/train_advanced_models.py
```

This will:
- Load and preprocess the data
- Engineer advanced features
- Train multiple ML models
- Evaluate and compare model performance
- Save the best models to `data/models/`

### 2. Start the API Server

Run the enhanced Flask API:

```bash
python src/api/enhanced_api.py
```

The API will be available at `http://localhost:5000`

### 3. Launch the React Dashboard

The new React frontend lives in `frontend/`. Install dependencies and start the Vite dev server:

```bash
cd frontend
npm install
npm run dev
```

The React app will proxy to the Flask API and be available at `http://localhost:5173`.

You can also build the frontend for production:

```bash
npm run build
```

## API Endpoints

### Main Endpoints

- `GET /` - API information and available endpoints
- `GET /health` - Health check
- `GET /models` - List available models
- `GET /model/info` - Get model information

### Prediction Endpoints

- `POST /predict` - Single prediction
  ```json
  {
    "FG": 10,
    "AST": 5,
    "TRB": 8,
    "3P%": 35.5,
    "FT%": 85.0,
    "STL": 2,
    "BLK": 1,
    "TOV": 3,
    "PF": 2,
    "model": "best"
  }
  ```

- `POST /predict/batch` - Batch predictions
- `POST /predict/player` - Predict with player name
- `POST /compare/players` - Compare multiple players

## Model Performance

The system includes multiple models with different strengths:

- **Linear Regression**: Fast, interpretable (R² ~0.85)
- **Random Forest**: Good generalization (R² ~0.88-0.90)
- **XGBoost**: High accuracy (R² ~0.90-0.92)
- **LightGBM**: Fast training, good accuracy (R² ~0.89-0.91)
- **Neural Network**: Complex patterns (R² ~0.88-0.91)
- **Ensemble**: Best overall performance (R² ~0.92+)

## Advanced Features

### Feature Engineering

The system automatically calculates:
- **eFG%** (Effective Field Goal Percentage)
- **TAR** (Turnover-to-Assist Ratio)
- **PER** (Player Efficiency Rating)
- **TS%** (True Shooting Percentage)
- **Usage Rate**
- **Rolling averages** (if date data available)
- **Interaction features**

### Dashboard Features

- Modern, responsive UI with gradient designs
- Interactive visualizations (radar charts, heatmaps, scatter plots)
- Real-time predictions integrated with API
- Player search and comparison tools
- Advanced analytics and multi-dimensional analysis

## Configuration

### Model Selection

You can specify which model to use in API requests:

```json
{
  "model": "best"  // Options: "best", "rf", "xgb", "lgbm", "nn", "ensemble"
}
```

### Feature Selection

The system automatically selects the best available features. Base features include:
- FG (Field Goals)
- AST (Assists)
- TRB (Total Rebounds)
- 3P% (Three-Point Percentage)
- FT% (Free Throw Percentage)
- STL (Steals)
- BLK (Blocks)
- TOV (Turnovers)
- PF (Personal Fouls)

## Development

### Adding New Models

1. Create a new model class in `src/models/advanced_models.py`
2. Add it to the `train_all_models()` function
3. Update the API to support the new model

### Adding New Features

1. Add feature calculation function in `src/data_processing/feature_engineering.py`
2. Include it in `engineer_all_features()`
3. Update `get_feature_list()`

## Troubleshooting

### API Not Connecting

- Ensure the API server is running on port 5000
- Check that models are loaded correctly
- Verify the model files exist in `data/models/`

### Model Training Issues

- Ensure all dependencies are installed
- Check that the dataset is in the correct format
- Verify sufficient memory for neural network training

### Dashboard Not Loading

- Check that Dash and Plotly are installed
- Verify the dataset path is correct
- Ensure port 8050 is available

## Future Enhancements

- [ ] Real-time NBA API integration
- [ ] Database integration for data persistence
- [ ] Team performance predictions
- [ ] Injury impact analysis
- [ ] Game outcome predictions
- [ ] Fantasy sports optimization
- [ ] Automated model retraining
- [ ] Model performance monitoring

## License

This project is part of a research paper on Real-Time Sports Analytics using AI and Machine Learning.

## Authors

- Jeevam Chivate
- Lokesh Khedekar

## Acknowledgments

Built for NBA analytics research at Vishwakarma Institute of Technology, Pune, India.


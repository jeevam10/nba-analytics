import pandas as pd
import joblib
from flask import Flask, request, jsonify
import os
import logging
import keras

# Initialize Flask app
app = Flask(__name__)

# Setup logging for debugging
logging.basicConfig(level=logging.INFO)

# Load the trained model and scaler
model_path = 'linear_model.pkl'  # Path to the saved model
scaler_path = 'scaler.pkl'  # Path to the saved scaler

# Check if the model and scaler files exist
if os.path.exists(model_path) and os.path.exists(scaler_path):
    model = joblib.load(model_path)
    scaler = joblib.load(scaler_path)
    logging.info("Model and scaler loaded successfully!")
else:
    logging.error("Model or scaler not found. Ensure both files are present in the correct directory.")
    exit(1)  # Exit if the files are not found

# Hardcode the feature columns (known from the model training)
model_columns = ['FG', 'AST', '3P%', 'FT%', 'STL', 'BLK', 'TOV', 'PF', 'TRB']

logging.info(f"Model expects the following feature columns: {model_columns}")

# Check feature names directly from model (if it's sklearn)
try:
    if hasattr(model, 'get_feature_names_out'):
        model_feature_names = model.get_feature_names_out()
        logging.info(f"Model feature names (from model itself): {model_feature_names}")
    else:
        logging.warning("Model does not have get_feature_names_out() method.")
except Exception as e:
    logging.error(f"Error retrieving feature names from model: {e}")

# Endpoint for home page
@app.route('/')
def home():
    return "Model is live and ready to make predictions!"

# Prediction endpoint
@app.route('/predict', methods=['POST'])
def predict():
    try:
        # Get the input data from the POST request (JSON)
        input_data = request.get_json()

        # Log received input data (for debugging)
        logging.info(f"Received input data: {input_data}")

        # Convert input data into DataFrame (assuming the keys match the feature names)
        data = pd.DataFrame([input_data])

        # Clean column names: Strip any leading/trailing spaces
        data.columns = data.columns.str.strip()  # Strips whitespace from column names
        model_columns_clean = [col.strip() for col in model_columns]  # Clean expected model columns

        # Log the columns that we are going to pass to the model
        logging.info(f"Data columns after cleaning: {data.columns.tolist()}")
        logging.info(f"Expected model columns: {model_columns_clean}")

        # Check if all required columns are in the data
        missing_columns = [col for col in model_columns_clean if col not in data.columns]
        if missing_columns:
            logging.error(f"Missing columns: {', '.join(missing_columns)}")
            # Add missing columns with default values (e.g., 0)
            for col in missing_columns:
                data[col] = 0  # Adding default value (0) for missing columns

        # Enforce the correct column order from the model
        data = data[model_columns_clean]

        # Log the columns after enforcing order (for debugging)
        logging.info(f"Data columns after enforcing order: {data.columns.tolist()}")

        # Check the order of columns that will be passed to the model
        logging.info(f"Final Data passed to model: \n{data.head()}")

        # Ensure the input data types are correct (e.g., numbers)
        for col in model_columns_clean:
            if not pd.api.types.is_numeric_dtype(data[col]):
                logging.error(f"Invalid data type for column '{col}'. Expected a numeric value.")
                return jsonify({'error': f"Invalid data type for column '{col}'. Expected a numeric value."}), 400

        # Scale the input data using the pre-fitted scaler
        scaled_data = scaler.transform(data)

        # Make prediction using the loaded model
        prediction = model.predict(scaled_data)

        # Return prediction as a JSON response
        return jsonify({'prediction': prediction.tolist()})

    except Exception as e:
        logging.error(f"Error during prediction: {str(e)}")
        return jsonify({'error': f'Error during prediction: {str(e)}'}), 400

# Run the app
if __name__ == '__main__':
    app.run(debug=True)

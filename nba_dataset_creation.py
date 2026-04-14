import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from sklearn.preprocessing import StandardScaler
import shap
import lime.lime_tabular
from hyperopt import fmin, tpe, hp, Trials
import joblib  # For model saving
from flask import Flask, request, jsonify
import os
print(os.getcwd())

# Step 1: Load the dataset
file_path = 'regular.csv'  # Replace with your file path
try:
    df = pd.read_csv(file_path, delimiter=';')
    print(f"Dataset '{file_path}' loaded successfully!")
except UnicodeDecodeError:
    print("UTF-8 encoding failed, trying ISO-8859-1 encoding...")
    df = pd.read_csv(file_path, delimiter=';', encoding='ISO-8859-1')
    print(f"Dataset '{file_path}' loaded successfully with ISO-8859-1 encoding!")

df.columns = df.columns.str.strip()  # Clean column names

# Step 2: Choose rebound column
if 'REB' in df.columns:
    rebound_column = 'REB'
elif 'TRB' in df.columns:
    rebound_column = 'TRB'
else:
    rebound_column = None
    print("No rebound column ('REB' or 'TRB') found. Proceeding without it.")

columns = ['FG', 'AST', rebound_column, '3P%', 'FT%', 'STL', 'BLK', 'TOV', 'PF', 'PTS'] if rebound_column else \
          ['FG', 'AST', '3P%', 'FT%', 'STL', 'BLK', 'TOV', 'PF', 'PTS']

df_model = df[columns].dropna()

# Step 3: Data preprocessing
X = df_model.drop('PTS', axis=1)
y = df_model['PTS']

# Train-test split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Scaling
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# Step 4: Train Linear Regression model
model = LinearRegression()
model.fit(X_train_scaled, y_train)

# Step 5: Model evaluation
y_pred = model.predict(X_test_scaled)
rmse = mean_squared_error(y_test, y_pred, squared=False)
mae = mean_absolute_error(y_test, y_pred)
r2 = r2_score(y_test, y_pred)

print(f'Root Mean Squared Error (RMSE): {rmse}')
print(f'Mean Absolute Error (MAE): {mae}')
print(f'R^2 Score: {r2}')

# Save the model and scaler
joblib.dump(model, 'linear_model.pkl')
joblib.dump(scaler, 'scaler.pkl')
print("Model and scaler saved successfully!")

# Visualizations
# Feature importance
plt.figure(figsize=(10, 6))
plt.barh(X.columns, model.coef_, color='skyblue')
plt.title('Feature Coefficients in Linear Regression')
plt.xlabel('Coefficient Value')
plt.ylabel('Features')
plt.tight_layout()
plt.show()

# Residuals distribution
residuals = y_test - y_pred
plt.figure(figsize=(10, 6))
sns.histplot(residuals, kde=True, color='red')
plt.title('Residuals Distribution')
plt.xlabel('Residuals')
plt.tight_layout()
plt.show()

# Predictions vs Actuals
plt.figure(figsize=(10, 6))
plt.scatter(y_test, y_pred, color='blue')
plt.plot([min(y_test), max(y_test)], [min(y_test), max(y_test)], color='red', lw=2)
plt.title('Predictions vs Actuals')
plt.xlabel('Actual PTS')
plt.ylabel('Predicted PTS')
plt.tight_layout()
plt.show()

# SHAP explanation
explainer = shap.LinearExplainer(model, X_train_scaled)
shap_values = explainer.shap_values(X_train_scaled)
shap.summary_plot(shap_values, X_train)

# LIME explanation
explainer_lime = lime.lime_tabular.LimeTabularExplainer(
    training_data=X_train_scaled,
    mode="regression",
    training_labels=y_train,
    feature_names=X.columns,
    class_names=['PTS'],
    discretize_continuous=True
)

i = 0  # Instance to explain
exp = explainer_lime.explain_instance(X_test_scaled[i], model.predict)
exp.as_pyplot_figure()
plt.title(f'LIME Explanation for Instance {i}')
plt.tight_layout()
plt.show()

# Hyperparameter optimization
def objective(params):
    model = LinearRegression(fit_intercept=params['fit_intercept'])
    model.fit(X_train_scaled, y_train)
    y_pred = model.predict(X_test_scaled)
    return mean_squared_error(y_test, y_pred)

space = {'fit_intercept': hp.choice('fit_intercept', [True, False])}
trials = Trials()
best = fmin(fn=objective, space=space, algo=tpe.suggest, max_evals=10, trials=trials)
print("Best hyperparameters found:", best)

# Step 6: Flask API for Deployment
app = Flask(__name__)

@app.route('/')
def home():
    return "Model is live and ready to make predictions!"

@app.route('/predict', methods=['POST'])
def predict():
    try:
        input_data = request.get_json()
        data = pd.DataFrame([input_data])
        scaled_data = scaler.transform(data)
        prediction = model.predict(scaled_data)
        return jsonify({'prediction': prediction.tolist()})
    except Exception as e:
        return jsonify({'error': str(e)})

if __name__ == '__main__':
    app.run(debug=True)

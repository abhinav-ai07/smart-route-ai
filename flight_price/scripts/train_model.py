import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import joblib
import os

def train_and_evaluate():
    data_path = "data/synthetic_flight_data.csv"
    print(f"Loading data from {data_path}...")
    try:
        df = pd.read_csv(data_path)
    except Exception as e:
        print(f"Error loading {data_path}: {e}")
        return

    # Feature Engineering
    print("Performing feature engineering...")
    
    # Selecting relevant features
    features = [
        'source_iata', 'dest_iata', 'distance_km', 'booking_window_days',
        'day_of_week', 'month', 'is_weekend', 'source_tier', 'dest_tier'
    ]
    target = 'final_price'
    
    X = df[features].copy()
    y = df[target]

    # Encoding categorical variables
    encoders = {}
    categorical_cols = ['source_iata', 'dest_iata', 'source_tier', 'dest_tier']
    
    for col in categorical_cols:
        le = LabelEncoder()
        X[col] = le.fit_transform(X[col])
        encoders[col] = le

    # Train test split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    print(f"Training XGBoost Regressor on {len(X_train)} samples...")
    # Initialize model
    model = xgb.XGBRegressor(
        objective='reg:squarederror',
        n_estimators=200,
        learning_rate=0.1,
        max_depth=6,
        random_state=42
    )

    # Train model
    model.fit(X_train, y_train)

    # Predictions
    print("Evaluating model...")
    predictions = model.predict(X_test)

    # Metrics
    rmse = np.sqrt(mean_squared_error(y_test, predictions))
    mae = mean_absolute_error(y_test, predictions)
    r2 = r2_score(y_test, predictions)

    print("-" * 30)
    print("Model Performance Metrics:")
    print(f"RMSE: {rmse:.2f} INR")
    print(f"MAE:  {mae:.2f} INR")
    print(f"R²:   {r2:.4f}")
    print("-" * 30)

    # Save model and encoders
    os.makedirs("model", exist_ok=True)
    model_path = "model/flight_price_xgb.pkl"
    encoder_path = "model/encoders.pkl"
    
    joblib.dump(model, model_path)
    joblib.dump(encoders, encoder_path)
    
    print(f"Model saved to {model_path}")
    print(f"Encoders saved to {encoder_path}")
    
    # Save a small sample of the test set for the API to have valid IATA codes
    valid_iatas = {
        'source_iata': df['source_iata'].unique().tolist(),
        'dest_iata': df['dest_iata'].unique().tolist()
    }
    joblib.dump(valid_iatas, "model/valid_iatas.pkl")

if __name__ == "__main__":
    train_and_evaluate()

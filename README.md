<<<<<<< HEAD
# AeroPredict AI - Flight Ticket Price Prediction Platform

A full-stack AI-powered SaaS platform that predicts airline ticket prices between Indian airports for future travel dates. This application uses a hybrid mathematical and Machine Learning model (XGBoost) trained on a synthetically generated dataset based on real-world constraints.

## Architecture

The project consists of:
1. **Frontend**: Next.js + React + Tailwind CSS + Framer Motion (Futuristic UI)
2. **Backend**: FastAPI (Python) serving ML model predictions.
3. **ML Pipeline**: XGBoost Regressor for price prediction with Data Engineering.

## Project Structure

- `/frontend` - Next.js React Application
- `/backend` - FastAPI Python API
- `/model` - Saved trained ML models and encoders
- `/data` - Contains generated synthetic flight data
- `/scripts` - Synthetic Data Generation and Model Training scripts

## Setup & Run Locally

### 1. Backend Setup

```bash
# Install dependencies
pip install pandas scikit-learn xgboost fastapi uvicorn joblib pydantic openpyxl

# Generate Synthetic Data (Optional, already provided)
python scripts/data_generator.py

# Train the ML Model (Optional, already trained)
python scripts/train_model.py

# Run FastAPI Backend
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

The API will run on `http://localhost:8000`. Swagger docs available at `http://localhost:8000/docs`.

### 2. Frontend Setup

```bash
cd frontend
# Install dependencies
npm install

# Run Development Server
npm run dev
```

The frontend will be available at `http://localhost:3000`.

## Machine Learning Details
The predictive model uses XGBoost regression trained on multiple dynamic factors:
- **Geographical**: Route Distances, Source/Destination Tiers
- **Temporal**: Booking Window, Day of Week, Month
- **Pricing Logic**: Weekend surges, Festival surges, Demand Multipliers

Performance Target achieved: RMSE < 1200 INR.

## Features
- **Intelligent Price Prediction**: Enter source, destination, and dates to get the expected ticket price.
- **Smart Recommendations**: The system suggests the best booking window based on AI trends.
- **Real-time Confidence Score**: Gives the confidence level of the prediction based on the route and booking distance.
- **Futuristic UI**: Built using glassmorphism, glowing neon borders, and dynamic Framer Motion animations.
=======
# smart-route-ai
AI-powered multi-modal route optimization system combining real-time data and intelligent decision making
>>>>>>> 31b1e1ad7e46ef0a692b25a71e6c94c76e93c5cd

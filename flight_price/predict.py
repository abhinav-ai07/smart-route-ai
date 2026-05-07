import joblib
import pandas as pd
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "model/flight_price_xgb.pkl")
ENCODER_PATH = os.path.join(BASE_DIR, "model/encoders.pkl")
DATA_PATH = os.path.join(BASE_DIR, "airportinfo.xlsx")

class FlightPricePredictor:
    def __init__(self):
        try:
            self.model = joblib.load(MODEL_PATH)
            self.encoders = joblib.load(ENCODER_PATH)
            self.dataset_stats = pd.read_excel(DATA_PATH)
        except Exception as e:
            print(f"Warning: Could not load model or data. Error: {e}")
            try:
                fallback_df = pd.read_csv(os.path.join(BASE_DIR, 'data', 'synthetic_flight_data.csv'))
                self.dataset_stats = fallback_df.rename(columns={
                    'source_iata': 'Source IATA',
                    'dest_iata': 'Destination IATA',
                    'source_tier': 'Source Tier',
                    'dest_tier': 'Destination Tier',
                    'distance_km': 'Distance (km)'
                })
            except Exception as fallback_err:
                print(f"Warning: Could not load fallback synthetic data. Error: {fallback_err}")
                self.dataset_stats = None

    def get_route_details(self, source_iata, dest_iata):
        if self.dataset_stats is None:
            return 1000, "Tier-2", "Tier-2"
        
        route = self.dataset_stats[(self.dataset_stats['Source IATA'] == source_iata) & (self.dataset_stats['Destination IATA'] == dest_iata)]
        if len(route) > 0:
            return route.iloc[0]['Distance (km)'], str(route.iloc[0]['Source Tier']), str(route.iloc[0]['Destination Tier'])
        
        route = self.dataset_stats[(self.dataset_stats['Source IATA'] == dest_iata) & (self.dataset_stats['Destination IATA'] == source_iata)]
        if len(route) > 0:
            return route.iloc[0]['Distance (km)'], str(route.iloc[0]['Destination Tier']), str(route.iloc[0]['Source Tier'])
        
        return 1000, "Tier-2", "Tier-2"

    def predict(self, source, destination, travel_date, booking_date):
        if self.model is None or self.encoders is None:
            raise ValueError("Model is not loaded.")
            
        try:
            travel_dt = datetime.strptime(travel_date, "%Y-%m-%d")
            booking_dt = datetime.strptime(booking_date, "%Y-%m-%d")
        except ValueError:
            raise ValueError("Invalid date format. Use YYYY-MM-DD")
            
        booking_window_days = (travel_dt - booking_dt).days
        if booking_window_days < 0:
            raise ValueError("Booking date cannot be after travel date")

        day_of_week = travel_dt.weekday()
        month = travel_dt.month
        is_weekend = 1 if day_of_week >= 5 else 0
        
        distance_km, source_tier, dest_tier = self.get_route_details(source, destination)
        
        if source not in self.encoders['source_iata'].classes_:
            encoded_source = 0
        else:
            encoded_source = self.encoders['source_iata'].transform([source])[0]
            
        if destination not in self.encoders['dest_iata'].classes_:
            encoded_dest = 0
        else:
            encoded_dest = self.encoders['dest_iata'].transform([destination])[0]
            
        if source_tier not in self.encoders['source_tier'].classes_:
            encoded_source_tier = 0
        else:
            encoded_source_tier = self.encoders['source_tier'].transform([source_tier])[0]
            
        if dest_tier not in self.encoders['dest_tier'].classes_:
            encoded_dest_tier = 0
        else:
            encoded_dest_tier = self.encoders['dest_tier'].transform([dest_tier])[0]

        features = pd.DataFrame([{
            'source_iata': encoded_source,
            'dest_iata': encoded_dest,
            'distance_km': distance_km,
            'booking_window_days': booking_window_days,
            'day_of_week': day_of_week,
            'month': month,
            'is_weekend': is_weekend,
            'source_tier': encoded_source_tier,
            'dest_tier': encoded_dest_tier
        }])
        
        predicted_price = self.model.predict(features)[0]
        
        confidence = 85
        if distance_km == 1000 and self.dataset_stats is not None:
            confidence -= 20
        if booking_window_days > 90:
            confidence -= 10
        
        if booking_window_days < 7:
            trend = "Very High Demand"
        elif booking_window_days < 15:
            trend = "High Demand"
        elif is_weekend:
            trend = "Weekend Surge"
        elif month in [5, 6, 10, 11, 12]:
            trend = "Seasonal Surge"
        else:
            trend = "Normal Demand"
            
        if booking_window_days <= 7:
            best_booking_window = "It's late. Book immediately to avoid further surge."
        elif booking_window_days <= 15:
            best_booking_window = "Book now. Prices are expected to rise soon."
        elif booking_window_days <= 30:
            best_booking_window = "Good time to book. Standard rates."
        else:
            best_booking_window = "Cheapest window. Optimal time to book."

        return {
            "predicted_price": max(1000, round(float(predicted_price), 0)),
            "confidence": min(98, max(50, confidence)),
            "trend": trend,
            "best_booking_window": best_booking_window
        }

if __name__ == "__main__":
    predictor = FlightPricePredictor()
    result = predictor.predict("DEL", "BOM", "2024-12-25", "2024-12-01")
    print("Prediction Result:", result)

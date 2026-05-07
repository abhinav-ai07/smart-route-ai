import pandas as pd
import numpy as np
import random
from datetime import timedelta, date
import os

# Set seed for reproducibility
np.random.seed(42)
random.seed(42)

def generate_synthetic_data(input_file="airportinfo.xlsx", output_file="data/synthetic_flight_data.csv", num_samples=100000):
    print(f"Loading base dataset from {input_file}...")
    try:
        base_df = pd.read_excel(input_file)
    except Exception as e:
        print(f"Error loading {input_file}: {e}")
        return
    
    routes = base_df.to_dict('records')
    
    synthetic_data = []
    
    # Dates to generate around
    start_date = date(2026, 5, 1)
    end_date = date(2027, 5, 1)
    date_range = [start_date + timedelta(days=x) for x in range((end_date - start_date).days)]
    
    print(f"Generating {num_samples} synthetic records...")
    
    for _ in range(num_samples):
        route = random.choice(routes)
        
        travel_date = random.choice(date_range)
        
        # Booking window (days before travel)
        # 0-3 days: 10%
        # 4-7 days: 20%
        # 8-15 days: 30%
        # 16-30 days: 25%
        # 30+ days: 15%
        window_choice = random.random()
        if window_choice < 0.10:
            booking_window = random.randint(0, 3)
        elif window_choice < 0.30:
            booking_window = random.randint(4, 7)
        elif window_choice < 0.60:
            booking_window = random.randint(8, 15)
        elif window_choice < 0.85:
            booking_window = random.randint(16, 30)
        else:
            booking_window = random.randint(31, 90)
            
        booking_date = travel_date - timedelta(days=booking_window)
        
        day_of_week = travel_date.weekday() # 0 = Monday, 6 = Sunday
        is_weekend = 1 if day_of_week >= 5 else 0
        month = travel_date.month
        
        # Seasonal Multipliers (Minimal variations to match real pricing)
        season_multiplier = 1.0
        if month in [5, 6]: # Summer peak in India
            season_multiplier = 1.03
        elif month in [10, 11, 12]: # Festival season (Diwali, Christmas)
            season_multiplier = 1.04
        elif month in [2, 3]: # Moderate travel months
            season_multiplier = 1.01
            
        # Weekend Surge (minimal)
        weekend_factor = 1.02 if is_weekend else 1.0
        
        # Booking Window Factor (very conservative)
        if booking_window <= 3:
            window_factor = 1.05
        elif booking_window <= 7:
            window_factor = 1.03
        elif booking_window <= 15:
            window_factor = 1.00
        elif booking_window <= 30:
            window_factor = 0.98
        else:
            window_factor = 0.95
            
        # Demand Factor (based on tiers - minimal variance)
        source_tier = str(route.get('Source Tier', 'Tier-2'))
        dest_tier = str(route.get('Destination Tier', 'Tier-2'))
        
        if 'Tier-1' in source_tier and 'Tier-1' in dest_tier:
            demand_factor = 1.02
        elif 'Tier-1' in source_tier or 'Tier-1' in dest_tier:
            demand_factor = 1.00
        else:
            demand_factor = 0.98
            
        # Use 0.80 scaling to get closer to actual base prices
        base_price = float(route.get('Base Price (INR)', 5000)) * 0.80
        
        # Random market noise (+- 3%)
        noise = random.uniform(0.97, 1.03)
        
        # Calculate raw multiplier with minimal variation
        total_multiplier = season_multiplier * weekend_factor * window_factor * demand_factor * noise
        total_multiplier = min(total_multiplier, 1.12) # Cap at +12% surge
        
        predicted_price = base_price * total_multiplier
        
        # Absolute safeguard for normal routes
        if base_price < 5000 and predicted_price > 7500:
            predicted_price = random.uniform(6000, 7500)
        
        synthetic_data.append({
            'source_city': route.get('Source City'),
            'source_iata': route.get('Source IATA'),
            'source_tier': source_tier,
            'dest_city': route.get('Destination City'),
            'dest_iata': route.get('Destination IATA'),
            'dest_tier': dest_tier,
            'distance_km': route.get('Distance (km)'),
            'travel_date': travel_date,
            'booking_date': booking_date,
            'booking_window_days': booking_window,
            'day_of_week': day_of_week,
            'month': month,
            'is_weekend': is_weekend,
            'base_price': base_price,
            'final_price': round(predicted_price, 2)
        })
        
    df = pd.DataFrame(synthetic_data)
    
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    df.to_csv(output_file, index=False)
    print(f"Successfully saved {len(df)} synthetic records to {output_file}")

if __name__ == "__main__":
    generate_synthetic_data()

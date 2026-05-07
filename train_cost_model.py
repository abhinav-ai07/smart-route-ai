import math

class RouteAI_FareEngine:
    def __init__(self):
        # 1. Base Fare Coefficients (BF)
        self.base_fares = {
            '2S': 0.25, 'SL': 0.50, '3E': 1.15, 
            '3A': 1.20, '2A': 1.80, '1A': 3.50
        }
        
        # 2. Fixed Fees
        self.res_fee = {'2S': 15, 'SL': 20, '3E': 40, '3A': 40, '2A': 50, '1A': 60}
        self.sf_fee = {'2S': 15, 'SL': 30, '3E': 45, '3A': 45, '2A': 45, '1A': 75}
        self.ac_classes = ['3E', '3A', '2A', '1A']

    def calculate_haversine_distance(self, lat1, lon1, lat2, lon2):
        R = 6371 
        dlat, dlon = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
        a = (math.sin(dlat / 2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2)**2)
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        return R * c

    def get_fare(self, displacement_km, travel_class, train_category="Mail/Express"):
        actual_track_dist = displacement_km * 1.3
        
        # --- VALIDATION RULES ---
        # 1. Shatabdi & Vande Bharat: Only 3A (CC) and 1A (EC) allowed
        if train_category in ["Shatabdi", "Vande Bharat"]:
            if travel_class not in ['3A', '1A']:
                return "N/A", round(actual_track_dist, 2)
        
        # 2. Rajdhani/Duronto: SL is N/A
        if train_category == "Rajdhani/Duronto" and travel_class == "SL":
            return "N/A", round(actual_track_dist, 2)

        # 1. Determine Base Fare (BF) & Multipliers
        bf = self.base_fares.get(travel_class, 0)
        m_df = 1.0 
        cc = 0 

        if train_category in ["Rajdhani/Duronto", "Shatabdi"]:
            if travel_class == '3A': bf = 1.30
            m_df = 1.2 # Dynamic Pricing
            cc = 400 if actual_track_dist < 1750 else 800
            
        elif train_category == "Vande Bharat":
            if travel_class == '3A': bf = 2.0
            elif travel_class == '1A': bf = 4.0
            cc = 400
            
        else:
            if actual_track_dist > 1500:
                if travel_class == '3A': bf = 0.85
                elif travel_class == '2A': bf = 1.10
                elif travel_class == 'SL': bf = 0.40

        # 2. Total Base Calculation
        total_base = (bf * actual_track_dist) * m_df
        
        # 3. Fixed Fees
        rf = self.res_fee.get(travel_class, 0)
        sf = self.sf_fee.get(travel_class, 0) if train_category != "Mail/Express" else 0
        
        # 4. GST Calculation (5% on AC Classes)
        fare_before_gst = total_base + rf + sf
        gst = (fare_before_gst * 0.05) if travel_class in self.ac_classes else 0
        
        total_fare = math.floor(fare_before_gst + gst) + cc
        
        # Format output for Shatabdi/Vande Bharat
        result = f"₹{total_fare}"
        if train_category in ["Shatabdi", "Vande Bharat"]:
            suffix = "(CC)" if travel_class == '3A' else "(EC)"
            result += f" {suffix}"
            
        return result, round(actual_track_dist, 2)

# --- EXECUTION ---
engine = RouteAI_FareEngine()

pune, bangalore = (18.5204, 73.8567), (12.9716, 77.5946)
displacement = engine.calculate_haversine_distance(pune[0], pune[1], bangalore[0], bangalore[1])
_, track_dist = engine.get_fare(displacement, 'SL')

print(f"Route: Pune to Bangalore")
print(f"Distance: {track_dist} km")
print("-" * 125)
header = f"{'Class':<6} | {'Mail/Exp':<10} | {'Superfast':<10} | {'Raj/Dur':<12} | {'Shatabdi':<14} | {'Vande Bharat':<14}"
print(header)
print("-" * 125)

categories = ["Mail/Express", "Superfast", "Rajdhani/Duronto", "Shatabdi", "Vande Bharat"]
classes = ['SL', '3A', '2A', '1A']

for t_class in classes:
    row = f"{t_class:<6}"
    for cat in categories:
        fare_str, _ = engine.get_fare(displacement, t_class, cat)
        # Adjusting column widths for the new labels
        if cat in ["Shatabdi", "Vande Bharat"]:
            row += f" | {fare_str:<12}"
        elif cat == "Rajdhani/Duronto":
            row += f" | {fare_str:<10}"
        else:
            row += f" | {fare_str:<8}"
    print(row)
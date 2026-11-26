"""
Data Loader and Synthetic Generator for Agriculture Datasets
Provides realistic benchmark datasets for:
1. Crop Recommendation (Soil NPK, pH, Temperature, Humidity, Rainfall -> Best Crop)
2. Fertilizer Recommendation (Soil Type, Crop, NPK, Moisture, Temp, Humidity -> Fertilizer)
"""

import os
import numpy as np
import pandas as pd

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")

def ensure_data_dir():
    os.makedirs(DATA_DIR, exist_ok=True)

def generate_crop_data(n_samples_per_crop=100, random_state=42):
    np.random.seed(random_state)
    crop_profiles = {
        'rice': {'N': (60, 100), 'P': (35, 60), 'K': (35, 45), 'temp': (20, 27), 'humidity': (80, 85), 'ph': (5.0, 6.8), 'rainfall': (180, 300)},
        'maize': {'N': (60, 100), 'P': (40, 60), 'K': (15, 25), 'temp': (18, 27), 'humidity': (55, 75), 'ph': (5.5, 7.5), 'rainfall': (60, 110)},
        'chickpea': {'N': (20, 60), 'P': (55, 80), 'K': (75, 85), 'temp': (17, 22), 'humidity': (14, 20), 'ph': (6.0, 8.5), 'rainfall': (65, 95)},
        'kidneybeans': {'N': (10, 40), 'P': (55, 80), 'K': (15, 25), 'temp': (15, 24), 'humidity': (18, 25), 'ph': (5.5, 6.0), 'rainfall': (60, 150)},
        'pigeonpeas': {'N': (10, 40), 'P': (55, 80), 'K': (18, 25), 'temp': (25, 35), 'humidity': (30, 65), 'ph': (5.5, 7.5), 'rainfall': (90, 170)},
        'mothbeans': {'N': (10, 40), 'P': (35, 60), 'K': (15, 25), 'temp': (24, 32), 'humidity': (40, 65), 'ph': (3.5, 9.5), 'rainfall': (30, 75)},
        'mungbean': {'N': (10, 40), 'P': (35, 60), 'K': (15, 25), 'temp': (27, 30), 'humidity': (80, 90), 'ph': (6.2, 7.2), 'rainfall': (35, 60)},
        'blackgram': {'N': (30, 60), 'P': (55, 80), 'K': (15, 25), 'temp': (25, 35), 'humidity': (60, 70), 'ph': (6.5, 7.5), 'rainfall': (60, 75)},
        'lentil': {'N': (10, 40), 'P': (55, 80), 'K': (15, 25), 'temp': (18, 30), 'humidity': (60, 70), 'ph': (6.0, 7.8), 'rainfall': (35, 55)},
        'pomegranate': {'N': (15, 40), 'P': (10, 25), 'K': (35, 45), 'temp': (18, 25), 'humidity': (85, 95), 'ph': (5.5, 7.2), 'rainfall': (100, 115)},
        'banana': {'N': (90, 120), 'P': (70, 95), 'K': (45, 55), 'temp': (25, 30), 'humidity': (75, 85), 'ph': (5.5, 6.5), 'rainfall': (90, 120)},
        'mango': {'N': (10, 40), 'P': (15, 40), 'K': (25, 35), 'temp': (27, 36), 'humidity': (45, 55), 'ph': (4.5, 7.0), 'rainfall': (85, 105)},
        'grapes': {'N': (15, 40), 'P': (120, 145), 'K': (195, 205), 'temp': (10, 40), 'humidity': (80, 85), 'ph': (5.5, 6.5), 'rainfall': (65, 75)},
        'watermelon': {'N': (80, 120), 'P': (5, 30), 'K': (45, 55), 'temp': (24, 27), 'humidity': (80, 90), 'ph': (6.0, 7.0), 'rainfall': (40, 60)},
        'muskmelon': {'N': (80, 120), 'P': (5, 30), 'K': (45, 55), 'temp': (27, 30), 'humidity': (90, 95), 'ph': (6.0, 6.8), 'rainfall': (20, 30)},
        'apple': {'N': (15, 40), 'P': (120, 145), 'K': (195, 205), 'temp': (21, 24), 'humidity': (90, 95), 'ph': (5.5, 6.5), 'rainfall': (100, 125)},
        'orange': {'N': (10, 40), 'P': (5, 30), 'K': (5, 15), 'temp': (10, 35), 'humidity': (90, 95), 'ph': (6.0, 8.0), 'rainfall': (100, 120)},
        'papaya': {'N': (40, 70), 'P': (45, 70), 'K': (45, 55), 'temp': (23, 44), 'humidity': (90, 95), 'ph': (6.5, 7.0), 'rainfall': (140, 250)},
        'coconut': {'N': (15, 40), 'P': (5, 30), 'K': (25, 35), 'temp': (25, 30), 'humidity': (90, 99), 'ph': (5.5, 6.5), 'rainfall': (130, 230)},
        'cotton': {'N': (100, 140), 'P': (35, 60), 'K': (15, 25), 'temp': (22, 26), 'humidity': (75, 85), 'ph': (6.0, 8.0), 'rainfall': (60, 100)},
        'jute': {'N': (60, 100), 'P': (35, 60), 'K': (35, 45), 'temp': (23, 26), 'humidity': (70, 90), 'ph': (6.0, 7.5), 'rainfall': (150, 200)},
        'coffee': {'N': (80, 120), 'P': (15, 40), 'K': (25, 35), 'temp': (23, 28), 'humidity': (50, 70), 'ph': (6.0, 7.5), 'rainfall': (115, 190)}
    }
    
    rows = []
    for crop, prof in crop_profiles.items():
        for _ in range(n_samples_per_crop):
            n = float(np.clip(np.random.normal(np.mean(prof['N']), (prof['N'][1] - prof['N'][0]) / 4), 0, 140))
            p = float(np.clip(np.random.normal(np.mean(prof['P']), (prof['P'][1] - prof['P'][0]) / 4), 5, 150))
            k = float(np.clip(np.random.normal(np.mean(prof['K']), (prof['K'][1] - prof['K'][0]) / 4), 5, 210))
            temp = float(np.clip(np.random.normal(np.mean(prof['temp']), 2.0), 8.0, 45.0))
            hum = float(np.clip(np.random.normal(np.mean(prof['humidity']), 3.0), 10.0, 100.0))
            ph = float(np.clip(np.random.normal(np.mean(prof['ph']), 0.3), 3.5, 9.9))
            rain = float(np.clip(np.random.normal(np.mean(prof['rainfall']), 10.0), 15.0, 320.0))
            rows.append({
                'N': round(n, 2),
                'P': round(p, 2),
                'K': round(k, 2),
                'temperature': round(temp, 2),
                'humidity': round(hum, 2),
                'ph': round(ph, 2),
                'rainfall': round(rain, 2),
                'label': crop
            })
            
    df = pd.DataFrame(rows)
    df = df.sample(frac=1.0, random_state=random_state).reset_index(drop=True)
    return df


def generate_fertilizer_data(n_samples_per_class=200, random_state=42):
    """
    Generates realistic, distinct agronomic profiles for 7 standard fertilizers:
    Urea, DAP, 14-35-14, 28-28-0, 17-17-17, 20-20, 10-26-26
    """
    np.random.seed(random_state)
    soil_types = ['Sandy', 'Loamy', 'Black', 'Red', 'Clayey']
    crop_types = ['Maize', 'Sugarcane', 'Cotton', 'Tobacco', 'Paddy', 'Barley', 'Wheat', 'Millets', 'Oil seeds', 'Pulses', 'Ground Nuts']
    
    fert_profiles = {
        'Urea': {
            'N': (5, 15), 'P': (25, 45), 'K': (25, 45),
            'temp': (25, 38), 'hum': (50, 75), 'moist': (30, 60)
        },
        'DAP': {
            'N': (25, 45), 'P': (5, 15), 'K': (25, 45),
            'temp': (22, 35), 'hum': (55, 80), 'moist': (35, 65)
        },
        '10-26-26': {
            'N': (25, 45), 'P': (10, 20), 'K': (5, 15),
            'temp': (20, 32), 'hum': (60, 85), 'moist': (40, 70)
        },
        '14-35-14': {
            'N': (12, 22), 'P': (5, 14), 'K': (12, 22),
            'temp': (24, 36), 'hum': (45, 70), 'moist': (25, 50)
        },
        '28-28-0': {
            'N': (8, 18), 'P': (8, 18), 'K': (40, 65),
            'temp': (24, 36), 'hum': (50, 75), 'moist': (30, 60)
        },
        '20-20': {
            'N': (10, 20), 'P': (10, 20), 'K': (25, 40),
            'temp': (22, 34), 'hum': (55, 80), 'moist': (35, 65)
        },
        '17-17-17': {
            'N': (8, 16), 'P': (8, 16), 'K': (8, 16),
            'temp': (20, 35), 'hum': (50, 80), 'moist': (30, 65)
        }
    }
    
    rows = []
    for fert, prof in fert_profiles.items():
        for _ in range(n_samples_per_class):
            soil = np.random.choice(soil_types)
            crop = np.random.choice(crop_types)
            temp = float(np.random.normal(np.mean(prof['temp']), 2.0))
            hum = float(np.random.normal(np.mean(prof['hum']), 3.0))
            moist = float(np.random.normal(np.mean(prof['moist']), 4.0))
            n = float(np.random.normal(np.mean(prof['N']), (prof['N'][1] - prof['N'][0]) / 4))
            p = float(np.random.normal(np.mean(prof['P']), (prof['P'][1] - prof['P'][0]) / 4))
            k = float(np.random.normal(np.mean(prof['K']), (prof['K'][1] - prof['K'][0]) / 4))
            
            rows.append({
                'Temperature': round(np.clip(temp, 15.0, 45.0), 1),
                'Humidity': round(np.clip(hum, 30.0, 95.0), 1),
                'Moisture': round(np.clip(moist, 15.0, 85.0), 1),
                'Soil_Type': soil,
                'Crop_Type': crop,
                'Nitrogen': round(np.clip(n, 2.0, 60.0), 1),
                'Potassium': round(np.clip(k, 2.0, 75.0), 1),
                'Phosphorous': round(np.clip(p, 2.0, 60.0), 1),
                'Fertilizer_Name': fert
            })
            
    df = pd.DataFrame(rows)
    df = df.sample(frac=1.0, random_state=random_state).reset_index(drop=True)
    return df


def prepare_and_save_data():
    ensure_data_dir()
    crop_path = os.path.join(DATA_DIR, "crop_recommendation.csv")
    fert_path = os.path.join(DATA_DIR, "fertilizer_recommendation.csv")
    
    crop_df = generate_crop_data()
    crop_df.to_csv(crop_path, index=False)
    print(f"[Data Loader] Saved crop dataset to {crop_path} ({len(crop_df)} records)")
    
    fert_df = generate_fertilizer_data()
    fert_df.to_csv(fert_path, index=False)
    print(f"[Data Loader] Saved fertilizer dataset to {fert_path} ({len(fert_df)} records)")

if __name__ == "__main__":
    prepare_and_save_data()

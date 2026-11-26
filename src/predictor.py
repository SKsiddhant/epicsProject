"""
Unified Prediction Engine
Combines Machine Learning inference with Agronomic Expert Rules.
Provides:
1. Crop Suitability Prediction (Top-K crops with confidence)
2. Fertilizer Recommendation (Predicted fertilizer, dosage per acre, application timing)
3. Soil Nutrient Gap & Sustainability Advisory
"""

import os
import joblib
import numpy as np
import pandas as pd
from agronomy_rules import analyze_soil_nutrient_status, calculate_dosage_and_schedule, ORGANIC_RECOMMENDATIONS

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
MODELS_DIR = os.path.join(BASE_DIR, "models")

class AgriculturePredictor:
    def __init__(self):
        crop_model_path = os.path.join(MODELS_DIR, "crop_model.pkl")
        fert_model_path = os.path.join(MODELS_DIR, "fertilizer_model.pkl")
        encoders_path = os.path.join(MODELS_DIR, "encoders.pkl")
        
        if not (os.path.exists(crop_model_path) and os.path.exists(fert_model_path)):
            raise FileNotFoundError("Models not found. Please run 'python src/train.py' first.")
            
        self.crop_model = joblib.load(crop_model_path)
        self.fert_model = joblib.load(fert_model_path)
        self.encoders = joblib.load(encoders_path)
        
        self.soil_encoder = self.encoders['soil_encoder']
        self.crop_encoder = self.encoders['crop_encoder']
        self.target_encoder = self.encoders['target_encoder']
        self.soil_types = self.encoders['soil_types']
        self.crop_types = self.encoders['crop_types']
        self.fertilizers = self.encoders['fertilizers']
        
    def predict_crop(self, N, P, K, temperature, humidity, ph, rainfall, top_k=3):
        """
        Predicts top recommended crops based on soil nutrients and climate parameters.
        Returns top_k crops with probabilities and rationale.
        """
        input_data = pd.DataFrame([{
            'N': float(N),
            'P': float(P),
            'K': float(K),
            'temperature': float(temperature),
            'humidity': float(humidity),
            'ph': float(ph),
            'rainfall': float(rainfall)
        }])
        
        probs = self.crop_model.predict_proba(input_data)[0]
        classes = self.crop_model.classes_
        
        top_indices = np.argsort(probs)[::-1][:top_k]
        
        results = []
        for idx in top_indices:
            crop_name = classes[idx]
            confidence = float(probs[idx])
            results.append({
                'crop': crop_name.capitalize(),
                'confidence_pct': round(confidence * 100, 2),
                'probability': round(confidence, 4)
            })
            
        return {
            'best_crop': results[0]['crop'],
            'best_confidence': results[0]['confidence_pct'],
            'top_recommendations': results,
            'input_parameters': {
                'N': N, 'P': P, 'K': K,
                'temperature': temperature,
                'humidity': humidity,
                'ph': ph,
                'rainfall': rainfall
            }
        }
        
    def predict_fertilizer(self, soil_type, crop_type, N, P, K, moisture, temperature, humidity, land_area_acres=1.0):
        """
        Recommends optimal fertilizer based on soil nutrient profile, soil type, and crop type.
        Includes dosage calculations, split schedules, and bio-fertilizer alternatives.
        """
        # Map crop_type safely to encoder vocabulary
        matched_crop = crop_type if crop_type in self.crop_types else 'Wheat'
        matched_soil = soil_type if soil_type in self.soil_types else 'Loamy'
        
        soil_code = self.soil_encoder.transform([matched_soil])[0]
        crop_code = self.crop_encoder.transform([matched_crop])[0]
        
        input_data = pd.DataFrame([{
            'Temperature': float(temperature),
            'Humidity': float(humidity),
            'Moisture': float(moisture),
            'Soil_Type_Code': soil_code,
            'Crop_Type_Code': crop_code,
            'Nitrogen': float(N),
            'Potassium': float(K),
            'Phosphorous': float(P)
        }])
        
        probs = self.fert_model.predict_proba(input_data)[0]
        pred_idx = np.argmax(probs)
        fertilizer_name = self.target_encoder.inverse_transform([pred_idx])[0]
        confidence = float(probs[pred_idx])
        
        # All probabilities
        fert_probs = []
        for i, c_name in enumerate(self.target_encoder.classes_):
            fert_probs.append({
                'fertilizer': c_name,
                'probability_pct': round(float(probs[i]) * 100, 2)
            })
        fert_probs = sorted(fert_probs, key=lambda x: x['probability_pct'], reverse=True)
        
        # Agronomic Analysis
        soil_analysis = analyze_soil_nutrient_status(N, P, K, matched_crop)
        dosage_info = calculate_dosage_and_schedule(fertilizer_name, matched_crop, soil_analysis, land_area_acres)
        
        # Determine relevant organic recommendations
        organic_advisory = []
        if soil_analysis['nitrogen']['deficit'] > 0:
            organic_advisory.append({
                'nutrient': 'Nitrogen (N)',
                'advice': ORGANIC_RECOMMENDATIONS['Nitrogen']
            })
        if soil_analysis['phosphorous']['deficit'] > 0:
            organic_advisory.append({
                'nutrient': 'Phosphorous (P)',
                'advice': ORGANIC_RECOMMENDATIONS['Phosphorous']
            })
        if soil_analysis['potassium']['deficit'] > 0:
            organic_advisory.append({
                'nutrient': 'Potassium (K)',
                'advice': ORGANIC_RECOMMENDATIONS['Potassium']
            })
        if not organic_advisory:
            organic_advisory.append({
                'nutrient': 'General Maintenance',
                'advice': ORGANIC_RECOMMENDATIONS['Nitrogen']
            })
            
        return {
            'recommended_fertilizer': fertilizer_name,
            'confidence_pct': round(confidence * 100, 2),
            'alternative_probabilities': fert_probs,
            'soil_analysis': soil_analysis,
            'dosage_and_schedule': dosage_info,
            'organic_alternatives': organic_advisory
        }

if __name__ == "__main__":
    predictor = AgriculturePredictor()
    crop_res = predictor.predict_crop(N=90, P=42, K=43, temperature=23, humidity=82, ph=6.5, rainfall=202)
    print("Crop Prediction Result:", crop_res['best_crop'], f"({crop_res['best_confidence']}%)")
    
    fert_res = predictor.predict_fertilizer(
        soil_type="Loamy", crop_type="Paddy", N=12, P=35, K=30, moisture=45, temperature=26, humidity=70, land_area_acres=2.5
    )
    print("Fertilizer Result:", fert_res['recommended_fertilizer'], f"({fert_res['confidence_pct']}%)")
    print(f"Total Dosage Needed: {fert_res['dosage_and_schedule']['total_amount_kg']} kg ({fert_res['dosage_and_schedule']['bags_50kg']} bags)")

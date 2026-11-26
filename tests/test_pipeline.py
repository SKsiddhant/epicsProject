"""
Unit Tests for the AI Fertilizer & Crop Recommendation System
Tests data generation, model inference, agronomic calculations, and IoT telemetry.
"""

import sys
import os
import unittest
import numpy as np

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), "src"))

from predictor import AgriculturePredictor
from agronomy_rules import analyze_soil_nutrient_status, calculate_dosage_and_schedule
from iot_simulator import IoTSensorNode
from soil_vision import SoilImageAnalyzer, SAMPLE_SOIL_DIR

class TestAgriculturePipeline(unittest.TestCase):
    
    @classmethod
    def setUpClass(cls):
        cls.predictor = AgriculturePredictor()
        cls.iot_node = IoTSensorNode()
        
    def test_crop_prediction_validity(self):
        # Rice scenario: High rainfall, high humidity, warm temperature
        res = self.predictor.predict_crop(
            N=80, P=45, K=40,
            temperature=24, humidity=82, ph=6.2, rainfall=220,
            top_k=3
        )
        self.assertIn('best_crop', res)
        self.assertEqual(len(res['top_recommendations']), 3)
        self.assertGreater(res['best_confidence'], 0.0)
        self.assertLessEqual(res['best_confidence'], 100.0)
        
    def test_fertilizer_prediction_nitrogen_deficit(self):
        # Low Nitrogen (10), Normal P and K -> Should recommend Urea
        res = self.predictor.predict_fertilizer(
            soil_type='Loamy',
            crop_type='Wheat',
            N=10, P=35, K=30,
            moisture=45, temperature=24, humidity=65,
            land_area_acres=2.0
        )
        self.assertIn('recommended_fertilizer', res)
        self.assertIn('dosage_and_schedule', res)
        dosage = res['dosage_and_schedule']
        self.assertGreater(dosage['total_amount_kg'], 0)
        self.assertGreater(dosage['bags_50kg'], 0)
        self.assertEqual(len(dosage['schedule']), 3) # Urea split schedule has 3 stages
        
    def test_fertilizer_prediction_phosphorus_deficit(self):
        # Normal N, Low P (8), Normal K -> Should recommend DAP or phosphate fertilizer
        res = self.predictor.predict_fertilizer(
            soil_type='Clayey',
            crop_type='Paddy',
            N=35, P=8, K=35,
            moisture=55, temperature=28, humidity=75,
            land_area_acres=1.5
        )
        self.assertIn(res['recommended_fertilizer'], ['DAP', '14-35-14', '20-20', '28-28-0'])
        self.assertEqual(res['soil_analysis']['phosphorous']['severity'], 'Critical')
        
    def test_agronomy_soil_status(self):
        status = analyze_soil_nutrient_status(n_val=10, p_val=50, k_val=50, crop_name='Wheat')
        self.assertEqual(status['nitrogen']['severity'], 'Critical')
        self.assertGreater(status['nitrogen']['deficit'], 0)
        
    def test_iot_simulator(self):
        telemetry = self.iot_node.read_scenario("cauvery_paddy")
        self.assertEqual(telemetry['crop_type'], 'Paddy')
        self.assertIn('Nitrogen', telemetry['telemetry'])
        self.assertIn('packet_hex', telemetry['hardware_info'])
        self.assertTrue(telemetry['hardware_info']['packet_hex'].startswith('01 03 06'))

    def test_soil_image_analyzer(self):
        analyzer = SoilImageAnalyzer()
        test_img_path = os.path.join(SAMPLE_SOIL_DIR, "red_soil.jpg")
        res = analyzer.analyze_image(test_img_path)
        self.assertIn('predicted_soil_type', res)
        self.assertIn('color_metrics', res)
        self.assertIn('baseline_nutrients', res)
        self.assertEqual(res['predicted_soil_type'], 'Red')

if __name__ == '__main__':
    unittest.main()

"""
Model Training and Evaluation Pipeline
Trains ML models for:
1. Crop Type Prediction (Random Forest on soil NPK, pH, climate parameters)
2. Fertilizer Recommendation (Random Forest on Soil Type, Crop Type, NPK, moisture, temp, humidity)
Serializes trained models and generates evaluation metadata (accuracy, feature importances).
"""

import os
import json
import joblib
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

from data_loader import prepare_and_save_data, DATA_DIR

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
MODELS_DIR = os.path.join(BASE_DIR, "models")

def ensure_models_dir():
    os.makedirs(MODELS_DIR, exist_ok=True)

def train_crop_model():
    print("=" * 60)
    print("[1/2] Training Crop Recommendation Model...")
    crop_csv = os.path.join(DATA_DIR, "crop_recommendation.csv")
    if not os.path.exists(crop_csv):
        prepare_and_save_data()
        
    df = pd.read_csv(crop_csv)
    feature_cols = ['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']
    X = df[feature_cols]
    y = df['label']
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    model = RandomForestClassifier(
        n_estimators=120,
        max_depth=16,
        random_state=42,
        n_jobs=-1
    )
    model.fit(X_train, y_train)
    
    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    cv_scores = cross_val_score(model, X, y, cv=5)
    
    feat_importances = dict(zip(feature_cols, [round(float(v), 4) for v in model.feature_importances_]))
    print(f" -> Crop Model Test Accuracy: {acc * 100:.2f}%")
    print(f" -> 5-Fold Cross Validation Mean: {cv_scores.mean() * 100:.2f}% (+/- {cv_scores.std() * 100:.2f}%)")
    print(f" -> Feature Importances: {feat_importances}")
    
    model_path = os.path.join(MODELS_DIR, "crop_model.pkl")
    joblib.dump(model, model_path)
    
    return {
        'model_name': 'Random Forest Classifier (Crop)',
        'accuracy': round(float(acc), 4),
        'cv_mean': round(float(cv_scores.mean()), 4),
        'cv_std': round(float(cv_scores.std()), 4),
        'features': feature_cols,
        'feature_importances': feat_importances,
        'unique_crops': sorted(df['label'].unique().tolist())
    }

def train_fertilizer_model():
    print("=" * 60)
    print("[2/2] Training Fertilizer Recommendation Model...")
    fert_csv = os.path.join(DATA_DIR, "fertilizer_recommendation.csv")
    if not os.path.exists(fert_csv):
        prepare_and_save_data()
        
    df = pd.read_csv(fert_csv)
    
    # Encoders for categorical features
    soil_encoder = LabelEncoder()
    crop_encoder = LabelEncoder()
    target_encoder = LabelEncoder()
    
    df['Soil_Type_Code'] = soil_encoder.fit_transform(df['Soil_Type'])
    df['Crop_Type_Code'] = crop_encoder.fit_transform(df['Crop_Type'])
    y = target_encoder.fit_transform(df['Fertilizer_Name'])
    
    feature_cols = [
        'Temperature', 'Humidity', 'Moisture',
        'Soil_Type_Code', 'Crop_Type_Code',
        'Nitrogen', 'Potassium', 'Phosphorous'
    ]
    X = df[feature_cols]
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    model = RandomForestClassifier(
        n_estimators=150,
        max_depth=14,
        random_state=42,
        n_jobs=-1
    )
    model.fit(X_train, y_train)
    
    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    cv_scores = cross_val_score(model, X, y, cv=5)
    
    feat_importances = dict(zip(feature_cols, [round(float(v), 4) for v in model.feature_importances_]))
    print(f" -> Fertilizer Model Test Accuracy: {acc * 100:.2f}%")
    print(f" -> 5-Fold Cross Validation Mean: {cv_scores.mean() * 100:.2f}% (+/- {cv_scores.std() * 100:.2f}%)")
    print(f" -> Feature Importances: {feat_importances}")
    
    model_path = os.path.join(MODELS_DIR, "fertilizer_model.pkl")
    encoders_path = os.path.join(MODELS_DIR, "encoders.pkl")
    
    joblib.dump(model, model_path)
    joblib.dump({
        'soil_encoder': soil_encoder,
        'crop_encoder': crop_encoder,
        'target_encoder': target_encoder,
        'soil_types': list(soil_encoder.classes_),
        'crop_types': list(crop_encoder.classes_),
        'fertilizers': list(target_encoder.classes_)
    }, encoders_path)
    
    # Generate confusion matrix data
    cm = confusion_matrix(y_test, y_pred)
    
    return {
        'model_name': 'Random Forest Classifier (Fertilizer)',
        'accuracy': round(float(acc), 4),
        'cv_mean': round(float(cv_scores.mean()), 4),
        'cv_std': round(float(cv_scores.std()), 4),
        'features': feature_cols,
        'feature_importances': feat_importances,
        'confusion_matrix': cm.tolist(),
        'classes': list(target_encoder.classes_)
    }

def main():
    ensure_models_dir()
    prepare_and_save_data()
    crop_meta = train_crop_model()
    fert_meta = train_fertilizer_model()
    
    metadata = {
        'crop_model': crop_meta,
        'fertilizer_model': fert_meta
    }
    meta_path = os.path.join(MODELS_DIR, "model_metadata.json")
    with open(meta_path, 'w') as f:
        json.dump(metadata, f, indent=2)
        
    print("=" * 60)
    print(f"[Done] All models and metadata saved successfully to {MODELS_DIR}")

if __name__ == "__main__":
    main()

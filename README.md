# 🌱 AI-Based Fertilizer Recommendation System Using Soil Nutrient Analysis and Crop Type Prediction

> **Broad Area:** Artificial Intelligence (AI) and Machine Learning in Agriculture  
> **Target Audience:** Engineering Students, EPICS Project Teams, Precision Agriculture Researchers, Smallholder Farmers

---

## 📌 1. Project Overview

The **AI-Based Fertilizer Recommendation System** is an end-to-end intelligent agricultural decision-support platform designed to optimize crop nutrition, minimize fertilizer wastage, lower agricultural input costs, and prevent environmental degradation caused by chemical overuse.

By synthesizing **uploaded soil photos (Computer Vision classification)**, **soil nutrient values (Nitrogen, Phosphorous, Potassium, pH)**, **soil taxonomy**, **crop physiological requirements**, and **real-time microclimatic telemetry (temperature, humidity, moisture, rainfall)**, the system provides:
1. **Computer Vision Soil Photo Diagnostic**: Classifies uploaded soil images (or live camera captures) into 5 major pedological classes (Black, Red, Loamy, Clayey, Sandy) using multi-spectral color moments (RGB, HSV, LAB), organic matter darkness, and Canny edge grain texture.
2. **The Most Suitable High-Yielding Crop**: Evaluates environmental parameters to select the top-3 high-yielding crops.
3. **The Exact Formulation of Chemical Fertilizer**: Recommends Urea, DAP, 14-35-14, 28-28-0, 17-17-17, 20-20, or 10-26-26.
4. **Quantitative Dosage Calculations**: Computes kg/acre, total kilograms, and standard 50 kg commercial bags.
5. **Split Application Timing Schedule**: Prescribes Basal application vs. Top dressing timelines.
6. **Sustainable Organic Biofertilizer Alternatives**: Recommends *Azotobacter*, *Rhizobium*, PSB, KMB, and Vermicompost.
7. **Simulated IoT Edge Telemetry**: RS485 Modbus RTU telemetry emulator with raw hex packet decoding.
8. **Interactive 3D & Visual Effects Lab**:
   - **🌍 3D Global Soil & Climate Explorer (Three.js)**: Drag & rotate 3D Earth, click agricultural regions to trigger ripple shocks, drop GPS pins, and view regional soil and fertilizer strategies.
   - **💡 Animated Lamp Krishi Portal**: Physics-based interactive pull-cord light switch, floating fireflies, and glassmorphism farmer/agronomist portal.
   - **🌓 Diurnal Photoperiod & Uptake Switcher**: Interactive day/night switch with shooting stars, moving clouds, and flying birds demonstrating day vs. night crop transpiration pull and root ion absorption.
9. **Integrated Developer & Architecture Portfolio (Mahesh P Pai)**:
   - Standalone modern React/Vite portfolio application running on `http://localhost:5173`.
   - Features fluid cursor dynamics (`SplashCursor`), `MagicBento`, `ScrollStack`, and showcases the **AI Precision Fertilizer & Crop Recommendation System** as its Flagship Project (001).
   - Embedded directly within the Streamlit dashboard under the `👨‍💻 Developer & Project Portfolio` navigation mode.

---

## 🏗️ 2. System Architecture

```mermaid
flowchart TD
    subgraph Data Sources
        S1["Manual Soil Test Report (N, P, K, pH)"]
        S2["IoT Edge Sensor Node (RS485 Modbus NPK Probe)"]
        S3["Weather & Environmental Telemetry (Temp, Hum, Rain)"]
    end

    subgraph Data Ingestion & Preprocessing
        DP["Data Normalization & Label Encoding"]
        S1 --> DP
        S2 --> DP
        S3 --> DP
    end

    subgraph Dual ML Inference Engine
        M1["Crop Suitability Classifier\n(Random Forest - 99.09% Acc)"]
        M2["Fertilizer Selection Model\n(Random Forest - 98.93% Acc)"]
        DP --> M1
        DP --> M2
        M1 -- Predicted Crop --> M2
    end

    subgraph Agronomic Expert Layer
        AR["Soil Deficit & Gap Analysis\n(ICAR & FAO RDF Benchmarks)"]
        DC["Dosage Calculator\n(kg/acre, 50kg Bags, Split Schedules)"]
        BIO["Organic & Biofertilizer Recommender"]
        M2 --> AR
        AR --> DC
        AR --> BIO
    end

    subgraph Presentation & Delivery
        UI["Streamlit Interactive Web Dashboard"]
        REP["Exportable Diagnostic Advisory"]
        DC --> UI
        BIO --> UI
        UI --> REP
    end
```

---

## ⚙️ 3. Folder Structure

```
epics/
├── app.py                             # Streamlit Interactive Web Application
├── requirements.txt                   # Python package dependencies
├── README.md                          # Project documentation & setup instructions
├── project_report.md                  # Complete Academic Project Report for EPICS submission
├── data/
│   ├── crop_recommendation.csv        # 2,200 samples across 22 crops
│   └── fertilizer_recommendation.csv  # 1,400 samples across 7 fertilizer formulations
├── models/
│   ├── crop_model.pkl                 # Serialized Crop Random Forest Model
│   ├── fertilizer_model.pkl           # Serialized Fertilizer Random Forest Model
│   ├── encoders.pkl                   # Label Encoders for soil and crop types
│   └── model_metadata.json            # Accuracy metrics, CV scores, and feature importances
├── src/
│   ├── __init__.py
│   ├── data_loader.py                 # Benchmark dataset generation & validation
│   ├── train.py                       # ML model training, cross-validation & evaluation
│   ├── predictor.py                   # Unified AI inference & advisory engine
│   ├── agronomy_rules.py              # ICAR/FAO nutrient rules, dosage & organic formulations
│   └── iot_simulator.py               # RS485 Modbus RTU IoT sensor node emulator
└── tests/
    └── test_pipeline.py               # Unit tests verifying ML predictions and agronomy rules
```

---

## 🚀 4. Quick Start & Installation

### Step 1: Clone or Open Directory
```bash
cd "c:\Users\asus\Desktop\desktop memory\coding workshop\epics"
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Train or Verify Models
```bash
python src/train.py
```
*Output will display cross-validation accuracy and save models to `/models`.*

### Step 4: Run Unit Tests
```bash
python tests/test_pipeline.py
```

### Step 5: Launch the Interactive Web Dashboard
```bash
streamlit run app.py
```
Open your browser at `http://localhost:8501`.

### Step 6 (Optional): Launch the Modern React Portfolio
```bash
cd portfolio
npm run preview   # or npm run dev
```
Open your browser at `http://localhost:5173`. Both applications are bi-directionally linked!

---

## 📊 5. Machine Learning Benchmarks

| Metric | Crop Recommendation Model | Fertilizer Recommendation Model |
| :--- | :--- | :--- |
| **Algorithm** | Random Forest Classifier (120 trees) | Random Forest Classifier (150 trees) |
| **Test Accuracy** | **99.09%** | **98.93%** |
| **5-Fold Cross-Validation** | **99.09% (±0.25%)** | **99.21% (±0.57%)** |
| **Input Features** | N, P, K, Temp, Humidity, pH, Rainfall (7) | Temp, Humidity, Moisture, Soil Type, Crop Type, N, P, K (8) |
| **Target Classes** | 22 Crops (Rice, Maize, Wheat, Cotton, etc.) | 7 Formulations (Urea, DAP, 14-35-14, 28-28-0, etc.) |

---

## 📡 6. IoT Hardware Integration Guide

The system supports telemetry streams conforming to the **RS-485 Modbus RTU** standard used by industrial agricultural optical soil probes:
- **Optical NPK Sensor**: Reads reflective spectroscopic response from soil for Nitrogen, Phosphorous, and Potassium.
- **Microcontroller**: ESP32 / Arduino Uno connected via MAX485 transceiver.
- **Baud Rate**: 9600 bps.
- **Modbus Frame Format**: `[Address: 0x01] [Function Code: 0x03] [Byte Count: 0x06] [N Hex] [P Hex] [K Hex] [CRC16]`

---

## 🤝 7. Community & EPICS Societal Impact

- **Farmer Economic Relief**: Reduces chemical fertilizer expenditures by ₹2,500 – ₹6,000 per acre per season.
- **Prevention of Soil Degradation**: Mitigates soil acidification, secondary salinity, and loss of beneficial microbial soil flora.
- **Groundwater Protection**: Lowers nitrate leaching and eutrophication in local village water bodies.
- **Food Security**: Enhances crop harvest yield by providing crop-specific balanced nutrition.

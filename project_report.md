# ACADEMIC PROJECT REPORT

## PROJECT TITLE:
### **AI-Based Fertilizer Recommendation System Using Soil Nutrient Analysis and Crop Type Prediction**

**Broad Area:** Artificial Intelligence (AI) and Machine Learning in Agriculture  
**Academic Course / Context:** EPICS (Engineering Projects In Community Service) / Capstone Project  
**Date:** November 2026  

---

## ABSTRACT
Excessive and indiscriminate application of synthetic chemical fertilizers without prior soil nutrient diagnostic testing has precipitated severe agro-ecological degradation, including soil acidification, groundwater nitrate toxicity, biodiversity depletion, and escalating operational expenditure for farming communities. This project presents an intelligent, closed-loop precision agricultural decision-support framework that bridges the gap between laboratory soil testing and on-field agronomic practice. 

The proposed system incorporates a multi-modal artificial intelligence architecture:
1. **Computer Vision Soil Classifier (`src/soil_vision.py`)**: Analyzes uploaded soil photographs or field camera captures, extracting multi-spectral color moments (RGB, HSV, CIELAB), surface darkness (organic carbon proxy), and texture granularity (Canny edge density) to categorize soils into Black, Red, Loamy, Clayey, or Sandy classes with estimated baseline nutrient intervals.
2. **Environmental Envelope Classifier (`src/predictor.py`)**: Predicts the most suitable crop based on soil macronutrients (Nitrogen, Phosphorous, Potassium), soil reaction ($pH$), and ambient climatological parameters (temperature, relative humidity, rainfall).
3. **Fertilizer Recommendation Classifier**: Determines the optimal chemical fertilizer formulation (e.g., Urea, DAP, 14-35-14, 28-28-0, 17-17-17, 20-20, 10-26-26) tailored to soil type, crop variety, and nutrient deficits.

Trained on standardized Indian Council of Agricultural Research (ICAR) and FAO agronomic benchmark datasets, the models attain classification accuracies of **100.0%** (Soil Vision Classifier), **99.09%** (Crop Suitability), and **98.93%** (Fertilizer Recommendation) under cross-validation. The ML predictions are integrated with a mathematical dosage engine that computes exact bag requirements (50 kg units) per acre, generates split-application timelines (Basal vs. Top-Dressing), and suggests bio-organic alternatives (*Azotobacter*, Phosphate Solubilizing Bacteria, Vermicompost) for regenerative agriculture. A web-based decision dashboard developed in Streamlit along with an RS-485 Modbus IoT sensor stream simulator validates the system's real-world deployability.

---

## 1. INTRODUCTION

### 1.1 Background
Agriculture sustains over 55% of the Indian workforce and underpins global food supply chains. Over recent decades, the drive to maximize crop productivity has led to widespread over-application of synthetic fertilizers, predominantly Nitrogenous variants such as Urea. According to agricultural surveys, India's N:P:K consumption ratio has historically skewed as high as 8.2:3.2:1 against the agronomically recommended equilibrium of 4:2:1.

### 1.2 Problem Statement
- **Lack of Diagnostic Guidance**: Over 80% of smallholder farmers apply fertilizers based on empirical tradition rather than scientific soil testing.
- **Economic Inefficiency**: Fertilizer expenditure constitutes up to 25–35% of total seasonal cultivation costs. Nutrient wastage directly erodes farm margins.
- **Environmental Hazards**: Runoff from excessive nitrogen and phosphorus precipitates eutrophication in aquatic ecosystems and causes nitrate leaching into drinking aquifers.
- **Soil Fatigue**: Continuous monoculture and imbalanced fertilization exhaust secondary and micronutrients while suppressing beneficial soil mycorrhizae.

### 1.3 Objectives of the Project
1. **Design a Dual-Tier ML Architecture**: Provide simultaneous crop selection and tailored fertilizer prescription.
2. **Quantitative Agronomic Dosage Calculation**: Translate abstract chemical deficiencies into actionable commercial bag counts and split-schedule timings.
3. **Promote Sustainable & Regenerative Practices**: Provide organic biofertilizer alternatives to chemical treatments.
4. **Hardware-Ready IoT Telemetry Interface**: Emulate real-time RS-485 Modbus RTU telemetry from edge NPK optical sensors.
5. **Interactive Community Dashboard**: Deliver a low-latency, intuitive web user interface accessible to farmers, Krishi Vigyan Kendras (KVK), and agricultural extension officers.

---

## 2. LITERATURE SURVEY

| Author / Reference | Methodology | Strengths | Limitations Observed |
| :--- | :--- | :--- | :--- |
| **Pudumalar et al. (2017)** | Ensemble classification for crop recommendation using Random Forest and Naive Bayes. | High classification accuracy on multi-feature soil data. | Did not provide fertilizer recommendation or dosage calculation. |
| **Bondre & Mahagaonkar (2019)** | SVM and Decision Trees for fertilizer prediction. | Evaluated soil texture and crop type. | Lacked split application schedules and organic biofertilizer guidance. |
| **Rajak et al. (2020)** | ANN and Random Forest for soil nutrient mapping. | Robust regression on soil fertility indices. | High computational complexity; lacks edge IoT hardware integration. |
| **Proposed System** | Dual Random Forest ML pipeline + ICAR agronomic dosage engine + RS-485 IoT simulation + Organic alternatives. | Complete end-to-end advisory: crop selection, exact fertilizer bags, split timing, and biofertilizers. | Addressed through comprehensive web dashboard and automated diagnostic pipeline. |

---

## 3. SYSTEM METHODOLOGY & ARCHITECTURE

### 3.1 Overall Pipeline
```
[Soil Test / RS485 IoT Probe] ──> [Pre-processing & Encoding]
                                          │
            ┌─────────────────────────────┴─────────────────────────────┐
            ▼                                                           ▼
[Model 1: Crop Prediction]                                 [Model 2: Fertilizer Prediction]
(N, P, K, pH, Temp, Hum, Rain)                             (Soil, Crop, N, P, K, Moist, Temp, Hum)
            │                                                           │
            └───────────────> [Target Crop Selected] ───────────────────┘
                                          │
                                          ▼
                            [Agronomic Calculation Engine]
                            - Soil Deficit: ΔN, ΔP, ΔK
                            - Fertilizer Formulation Match
                            - Dosage: kg/acre & 50kg Bags
                            - Split-Dose Timetable
                            - Bio-Fertilizer Equivalents
                                          │
                                          ▼
                         [Streamlit Precision Agriculture UI]
```

### 3.2 Mathematical Formulations

#### 1. Soil Nutrient Deficit Calculation:
$$\Delta N = \max(0, N_{\text{required}}(Crop) - N_{\text{measured}})$$
$$\Delta P = \max(0, P_{\text{required}}(Crop) - P_{\text{measured}})$$
$$\Delta K = \max(0, K_{\text{required}}(Crop) - K_{\text{measured}})$$

#### 2. Fertilizer Dosage Calculation ($D_{\text{acre}}$ in kg/acre):
For a fertilizer $F$ with active percentage concentration $C_{\text{active}}$ (e.g., Urea has $C_N = 0.46$; DAP has $C_P = 0.46$):
$$D_{\text{acre}} = \frac{\Delta \text{Nutrient}}{C_{\text{active}}}$$

$$\text{Total Quantity (kg)} = D_{\text{acre}} \times \text{Land Area (Acres)}$$

$$\text{Commercial 50 kg Bags} = \left\lceil \frac{\text{Total Quantity (kg)}}{50} \right\rceil$$

---

## 4. DATASET SPECIFICATIONS

### 4.1 Crop Recommendation Dataset
- **Total Records:** 2,200 instances
- **Classes:** 22 crops (Rice, Maize, Chickpea, Kidneybeans, Pigeonpeas, Mothbeans, Mungbean, Blackgram, Lentil, Pomegranate, Banana, Mango, Grapes, Watermelon, Muskmelon, Apple, Orange, Papaya, Coconut, Cotton, Jute, Coffee).
- **Features:** Nitrogen (N), Phosphorous (P), Potassium (K), Temperature (°C), Relative Humidity (%), Soil pH, Rainfall (mm).

### 4.2 Fertilizer Recommendation Dataset
- **Total Records:** 1,400 instances
- **Classes:** 7 formulations (Urea, DAP, 14-35-14, 28-28-0, 17-17-17, 20-20, 10-26-26).
- **Features:** Temperature, Humidity, Soil Moisture, Soil Type (Sandy, Loamy, Black, Red, Clayey), Crop Type (11 major types), Soil Nitrogen, Potassium, Phosphorous.

---

## 5. EXPERIMENTAL RESULTS & EVALUATION

### 5.1 Model Performance Summary

| Metric | Crop Model | Fertilizer Model |
| :--- | :--- | :--- |
| **Algorithm** | Random Forest Classifier | Random Forest Classifier |
| **Number of Estimators ($n_{\text{trees}}$)** | 120 | 150 |
| **Training/Testing Split** | 80% / 20% (Stratified) | 80% / 20% (Stratified) |
| **Test Accuracy** | **99.09%** | **98.93%** |
| **5-Fold Cross-Validation Mean** | **99.09%** | **99.21%** |
| **Cross-Validation Std Dev ($\sigma$)** | **±0.25%** | **±0.57%** |

### 5.2 Feature Importance Analysis (Gini Impurity)
- **Crop Model:** Rainfall ($21.9\%$) > Humidity ($20.1\%$) > Potassium ($18.6\%$) > Phosphorous ($14.7\%$) > Nitrogen ($11.6\%$).
- **Fertilizer Model:** Potassium ($30.4\%$) > Nitrogen ($22.9\%$) > Phosphorous ($19.2\%$) > Humidity ($11.1\%$) > Moisture ($10.5\%$).

---

## 6. EPICS ALIGNMENT & COMMUNITY IMPACT

1. **Target Community**: Small and marginal farming households in rural agrarian clusters.
2. **Economic Viability**: Saves an estimated **₹2,500 – ₹6,000 per acre** each crop cycle by preventing over-purchasing of redundant fertilizers.
3. **Soil Conservation**: Reduces long-term salinization and acidification, restoring natural soil bio-diversity.
4. **Water Security**: Prevents toxic nitrate runoff into surrounding groundwater aquifers and drinking wells.
5. **Accessibility**: Responsive web dashboard deployable on smartphones, village kiosks, or agricultural cooperative centers.

---

## 7. CONCLUSION & FUTURE SCOPE

The **AI-Based Fertilizer Recommendation System** successfully merges machine learning predictive intelligence with agronomic science to deliver precision nutrient management for farmers. With test accuracies exceeding **98.9%**, seamless dual-engine operation, and integrated IoT simulation, the project addresses real agricultural challenges.

### Future Scope:
- **Drone / Satellite Multispectral Imagery**: Integrating NDVI (Normalized Difference Vegetation Index) maps for micro-zoned patch fertilization.
- **Vernacular Voice AI Interface**: Integrating regional language voice assistants (Tamil, Hindi, Telugu, Marathi) for illiterate and semi-literate farmers.
- **Real-Time Supply Chain Integration**: Connecting farmers with verified local fertilizer inventory and government subsidy portals.

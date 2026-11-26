"""
Agronomy Knowledge Base and Fertilizer Dosage Calculator
Adheres to Indian Council of Agricultural Research (ICAR) and FAO guidelines.
Translates soil test deficits into exact fertilizer quantities (kg/acre),
application schedules (Basal vs Top Dressing), and organic bio-fertilizer alternatives.
"""

# Standard Recommended Dose of Fertilizer (RDF) in N-P-K (kg/acre) for Indian crops
CROP_NUTRIENT_REQUIREMENTS = {
    'Rice': {'N': 48, 'P': 24, 'K': 24, 'ph_min': 5.5, 'ph_max': 7.0, 'water_req': 'High'},
    'Paddy': {'N': 48, 'P': 24, 'K': 24, 'ph_min': 5.5, 'ph_max': 7.0, 'water_req': 'High'},
    'Wheat': {'N': 48, 'P': 24, 'K': 16, 'ph_min': 6.0, 'ph_max': 7.5, 'water_req': 'Medium'},
    'Maize': {'N': 48, 'P': 24, 'K': 20, 'ph_min': 5.8, 'ph_max': 7.5, 'water_req': 'Medium'},
    'Cotton': {'N': 40, 'P': 20, 'K': 20, 'ph_min': 6.0, 'ph_max': 8.0, 'water_req': 'Medium'},
    'Sugarcane': {'N': 100, 'P': 40, 'K': 50, 'ph_min': 6.5, 'ph_max': 7.5, 'water_req': 'Very High'},
    'Tobacco': {'N': 35, 'P': 20, 'K': 30, 'ph_min': 5.5, 'ph_max': 6.8, 'water_req': 'Medium'},
    'Barley': {'N': 25, 'P': 15, 'K': 12, 'ph_min': 6.0, 'ph_max': 7.5, 'water_req': 'Low'},
    'Millets': {'N': 20, 'P': 10, 'K': 10, 'ph_min': 5.5, 'ph_max': 7.5, 'water_req': 'Low'},
    'Oil seeds': {'N': 30, 'P': 20, 'K': 15, 'ph_min': 6.0, 'ph_max': 7.2, 'water_req': 'Low-Medium'},
    'Pulses': {'N': 10, 'P': 20, 'K': 10, 'ph_min': 6.0, 'ph_max': 7.5, 'water_req': 'Low'},
    'Ground Nuts': {'N': 10, 'P': 25, 'K': 20, 'ph_min': 5.8, 'ph_max': 7.0, 'water_req': 'Medium'},
    'Chickpea': {'N': 10, 'P': 25, 'K': 15, 'ph_min': 6.0, 'ph_max': 7.5, 'water_req': 'Low'},
    'Banana': {'N': 80, 'P': 35, 'K': 100, 'ph_min': 6.0, 'ph_max': 7.5, 'water_req': 'High'},
    'Coffee': {'N': 60, 'P': 45, 'K': 60, 'ph_min': 5.5, 'ph_max': 6.5, 'water_req': 'Medium'},
    'Default': {'N': 40, 'P': 20, 'K': 20, 'ph_min': 6.0, 'ph_max': 7.5, 'water_req': 'Medium'}
}

# Fertilizer nutrient percentage compositions (N% - P2O5% - K2O%)
FERTILIZER_COMPOSITION = {
    'Urea': {'N': 0.46, 'P': 0.00, 'K': 0.00, 'description': 'High-analysis nitrogenous fertilizer containing 46% N.'},
    'DAP': {'N': 0.18, 'P': 0.46, 'K': 0.00, 'description': 'Di-Ammonium Phosphate delivering 18% N and 46% water-soluble P2O5.'},
    '14-35-14': {'N': 0.14, 'P': 0.35, 'K': 0.14, 'description': 'High phosphate complex fertilizer ideal for root establishment.'},
    '28-28-0': {'N': 0.28, 'P': 0.28, 'K': 0.00, 'description': 'Nitrophosphate complex supplying equal ratio of Nitrogen and Phosphate.'},
    '17-17-17': {'N': 0.17, 'P': 0.17, 'K': 0.17, 'description': 'Complete balanced NPK fertilizer in homogeneous granule form.'},
    '20-20': {'N': 0.20, 'P': 0.20, 'K': 0.00, 'description': 'Ammonium Phosphate Sulphate, provides essential N and P plus Sulphur.'},
    '10-26-26': {'N': 0.10, 'P': 0.26, 'K': 0.26, 'description': 'Potash and phosphorus heavy complex, builds stress and disease resilience.'}
}

# Sustainable & Organic Biofertilizer Alternatives
ORGANIC_RECOMMENDATIONS = {
    'Nitrogen': {
        'organic_source': 'Well-decomposed Farm Yard Manure (FYM) or Vermicompost',
        'biofertilizer': 'Azotobacter (for non-legumes) or Rhizobium culture (for legumes/pulses)',
        'green_manure': 'Sesbania (Dhaincha) or Sunhemp incorporated 45 days prior to planting',
        'dosage_guideline': '5 to 8 tonnes FYM/acre or 2 tonnes Vermicompost/acre'
    },
    'Phosphorous': {
        'organic_source': 'Bone meal, Steamed Rock Phosphate, or Prom (Phosphate Rich Organic Manure)',
        'biofertilizer': 'PSB (Phosphate Solubilizing Bacteria - Pseudomonas / Bacillus megaterium)',
        'dosage_guideline': '2 kg PSB liquid formulation mixed with 200 kg FYM per acre'
    },
    'Potassium': {
        'organic_source': 'Wood ash, Banana peel bio-slurry, or Potash-mobilizing mycorrhiza',
        'biofertilizer': 'KMB (Potassium Mobilizing Bacteria - Frateuria aurantia)',
        'dosage_guideline': '1-2 liters KMB per acre applied through drip or drenching'
    }
}

def analyze_soil_nutrient_status(n_val, p_val, k_val, crop_name='Default'):
    """
    Evaluates soil nutrient levels against crop requirements.
    Classifies each nutrient as 'Deficient', 'Optimal', or 'Surplus'.
    """
    crop_key = crop_name if crop_name in CROP_NUTRIENT_REQUIREMENTS else 'Default'
    req = CROP_NUTRIENT_REQUIREMENTS[crop_key]
    
    def classify(val, req_val):
        deficit = req_val - val
        if val < req_val * 0.7:
            status = 'Deficient (Low)'
            severity = 'Critical'
        elif val < req_val:
            status = 'Moderate Deficit'
            severity = 'Medium'
        elif val <= req_val * 1.3:
            status = 'Optimal (Sufficient)'
            severity = 'Optimal'
        else:
            status = 'Surplus (Excess)'
            severity = 'Surplus'
        return status, severity, max(0.0, deficit)

    n_status, n_sev, n_def = classify(n_val, req['N'])
    p_status, p_sev, p_def = classify(p_val, req['P'])
    k_status, k_sev, k_def = classify(k_val, req['K'])
    
    return {
        'crop': crop_key,
        'crop_target': req,
        'nitrogen': {'measured': n_val, 'required': req['N'], 'status': n_status, 'severity': n_sev, 'deficit': round(n_def, 1)},
        'phosphorous': {'measured': p_val, 'required': req['P'], 'status': p_status, 'severity': p_sev, 'deficit': round(p_def, 1)},
        'potassium': {'measured': k_val, 'required': req['K'], 'status': k_status, 'severity': k_sev, 'deficit': round(k_def, 1)}
    }

def calculate_dosage_and_schedule(fertilizer_name, crop_name, soil_analysis, land_area_acres=1.0):
    """
    Calculates exact fertilizer application rate (kg/acre, bags/acre)
    and split application schedule based on agronomic best practices.
    """
    comp = FERTILIZER_COMPOSITION.get(fertilizer_name, {'N': 0.2, 'P': 0.2, 'K': 0.0, 'description': 'Standard complex fertilizer'})
    
    n_def = soil_analysis['nitrogen']['deficit']
    p_def = soil_analysis['phosphorous']['deficit']
    k_def = soil_analysis['potassium']['deficit']
    
    # Calculate required quantity of this fertilizer based on its primary active component
    if 'Urea' in fertilizer_name:
        needed_kg = (n_def / 0.46) if n_def > 0 else 30.0
    elif 'DAP' in fertilizer_name:
        needed_kg = (p_def / 0.46) if p_def > 0 else 35.0
    elif fertilizer_name == '10-26-26':
        needed_kg = max(k_def / 0.26, p_def / 0.26) if (k_def > 0 or p_def > 0) else 40.0
    elif fertilizer_name in ['14-35-14', '20-20', '28-28-0']:
        needed_kg = max(p_def / 0.35, n_def / 0.28) if (p_def > 0 or n_def > 0) else 35.0
    else: # 17-17-17
        needed_kg = max(n_def / 0.17, p_def / 0.17, k_def / 0.17) if (n_def > 0 or p_def > 0 or k_def > 0) else 40.0
        
    # Minimum practical dosage clamp
    dosage_kg_per_acre = round(max(15.0, min(120.0, needed_kg)), 1)
    total_dosage_kg = round(dosage_kg_per_acre * land_area_acres, 1)
    total_50kg_bags = round(total_dosage_kg / 50.0, 2)
    
    # Split schedule
    if fertilizer_name in ['DAP', '14-35-14', '10-26-26', '17-17-17']:
        schedule = [
            {'stage': 'Basal Application (At Sowing / Transplanting)', 'ratio': '75%', 'amount_kg': round(total_dosage_kg * 0.75, 1), 'instructions': 'Incorporate thoroughly into soil 3-5 cm below seed level.'},
            {'stage': 'Vegetative / Tillering Stage (30-40 Days After Sowing)', 'ratio': '25%', 'amount_kg': round(total_dosage_kg * 0.25, 1), 'instructions': 'Top-dress along root zone followed by light irrigation.'}
        ]
    else: # Urea / Nitrogenous
        schedule = [
            {'stage': 'Basal Application (At Planting)', 'ratio': '33%', 'amount_kg': round(total_dosage_kg * 0.33, 1), 'instructions': 'Broadcast and incorporate prior to final plowing.'},
            {'stage': 'Active Vegetative Growth (30 DAS)', 'ratio': '33%', 'amount_kg': round(total_dosage_kg * 0.33, 1), 'instructions': 'Side-dress when soil has optimum moisture.'},
            {'stage': 'Panicle / Flowering Initiation (55-60 DAS)', 'ratio': '34%', 'amount_kg': round(total_dosage_kg * 0.34, 1), 'instructions': 'Final top-dressing before reproductive phase.'}
        ]
        
    return {
        'fertilizer_name': fertilizer_name,
        'description': comp['description'],
        'dosage_per_acre_kg': dosage_kg_per_acre,
        'total_amount_kg': total_dosage_kg,
        'bags_50kg': total_50kg_bags,
        'land_area_acres': land_area_acres,
        'schedule': schedule
    }

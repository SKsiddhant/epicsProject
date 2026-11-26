"""
FastAPI Server for AI Soil & Fertilizer Recommendation System
Exposes REST API endpoints for:
1. /api/predict/crop - Predicts best crop from soil nutrients and climate
2. /api/predict/fertilizer - Recommends fertilizer and calculates exact dosage/bags
3. /api/analyze/soil-image - Computer vision classification of soil photos
4. /api/iot/telemetry - RS-485 Modbus RTU telemetry simulation
5. Mounts static files from web/
"""

import os
import sys
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel
from typing import Optional

BASE_DIR = os.path.dirname(__file__)
SRC_DIR = os.path.join(BASE_DIR, "src")
WEB_DIR = os.path.join(BASE_DIR, "web")
SAMPLE_SOIL_DIR = os.path.join(BASE_DIR, "data", "sample_soils")

if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from predictor import AgriculturePredictor
from soil_vision import SoilImageAnalyzer
from iot_simulator import IoTSensorNode, PRESET_SCENARIOS

app = FastAPI(title="AI Soil & Fertilizer System API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize ML engines
predictor = AgriculturePredictor()
vision_analyzer = SoilImageAnalyzer()
iot_node = IoTSensorNode(node_id="AGRI-NODE-VIT-01")

class CropRequest(BaseModel):
    N: float
    P: float
    K: float
    temperature: float
    humidity: float
    ph: float
    rainfall: float
    top_k: Optional[int] = 3

class FertilizerRequest(BaseModel):
    soil_type: str
    crop_type: str
    N: float
    P: float
    K: float
    moisture: float
    temperature: float
    humidity: float
    land_area_acres: Optional[float] = 1.0

@app.post("/api/predict/crop")
async def api_predict_crop(req: CropRequest):
    try:
        res = predictor.predict_crop(
            N=req.N, P=req.P, K=req.K,
            temperature=req.temperature,
            humidity=req.humidity,
            ph=req.ph,
            rainfall=req.rainfall,
            top_k=req.top_k or 3
        )
        return JSONResponse(content={"status": "success", "data": res})
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})

@app.post("/api/predict/fertilizer")
async def api_predict_fertilizer(req: FertilizerRequest):
    try:
        res = predictor.predict_fertilizer(
            soil_type=req.soil_type,
            crop_type=req.crop_type,
            N=req.N, P=req.P, K=req.K,
            moisture=req.moisture,
            temperature=req.temperature,
            humidity=req.humidity,
            land_area_acres=req.land_area_acres or 1.0
        )
        return JSONResponse(content={"status": "success", "data": res})
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})

@app.post("/api/analyze/soil-image")
async def api_analyze_soil_image(file: UploadFile = File(...)):
    try:
        contents = await file.read()
        res = vision_analyzer.analyze_image(contents)
        return JSONResponse(content={"status": "success", "data": res})
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})

@app.get("/api/analyze/sample-soil/{specimen}")
async def api_analyze_sample_soil(specimen: str):
    try:
        specimen_file = f"{specimen.lower()}_soil.jpg"
        p = os.path.join(SAMPLE_SOIL_DIR, specimen_file)
        if not os.path.exists(p):
            return JSONResponse(status_code=404, content={"status": "error", "message": "Specimen not found"})
        res = vision_analyzer.analyze_image(p)
        return JSONResponse(content={"status": "success", "data": res})
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})

@app.get("/api/iot/telemetry")
async def api_iot_telemetry(scenario: Optional[str] = "punjab_wheat"):
    try:
        packet = iot_node.read_scenario(scenario)
        return JSONResponse(content={"status": "success", "data": packet})
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})

@app.get("/api/iot/scenarios")
async def api_iot_scenarios():
    return JSONResponse(content={"status": "success", "data": PRESET_SCENARIOS})

# Mount Data Directory for sample images
DATA_DIR = os.path.join(BASE_DIR, "data")
if os.path.exists(DATA_DIR):
    app.mount("/data", StaticFiles(directory=DATA_DIR), name="data")

# Mount Web Directory
os.makedirs(WEB_DIR, exist_ok=True)
app.mount("/", StaticFiles(directory=WEB_DIR, html=True), name="web")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)

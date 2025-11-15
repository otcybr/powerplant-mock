from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import numpy as np
import json
import os
from datetime import datetime
import uuid

# Create FastAPI app
app = FastAPI(title="Power Plant Simulator API", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

# Serve static files (CSS, JS, images)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Serve the main HTML file
@app.get("/")
async def read_index():
    return FileResponse("static/index.html")

# Serve other HTML files
@app.get("/{filename}")
async def serve_html(filename: str):
    if filename.endswith('.html'):
        file_path = f"static/{filename}"
        if os.path.exists(file_path):
            return FileResponse(file_path)
        else:
            raise HTTPException(status_code=404, detail=f"File {filename} not found")
    raise HTTPException(status_code=404, detail="Not found")

# API Models
class SimulationRequest(BaseModel):
    initial_load: float
    final_load: float
    duration: int
    time_step: float
    scenario_type: str
    initial_temperature: float
    include_power_model: bool = True
    include_stress_model: bool = True
    save_results: bool = False

class SimulationResponse(BaseModel):
    simulation_id: str
    time: List[float]
    load_profile: List[float]
    power_output: Optional[List[float]] = None
    pressure: List[float]
    temperature: List[float]
    surface_stress: Optional[List[float]] = None
    bore_stress: Optional[List[float]] = None
    metrics: Dict[str, float]

# API Routes
@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.get("/api/v1/models")
async def get_models():
    return {
        "pressure": {
            "description": "Pressure dynamics model",
            "parameters": {"C1": 200.0, "beta": 1.5, "tau_p": 30.0}
        },
        "temperature": {
            "description": "Temperature dynamics model", 
            "parameters": {"a1": 1.5, "a2": 0.8, "tau_t": 60.0}
        },
        "stress": {
            "description": "Thermal stress model",
            "parameters": {"k_surface": 150.0, "k_bore": 180.0, "stress_limit": 231.0}
        },
        "power": {
            "description": "Power output model",
            "parameters": {"efficiency": 0.85, "response_time": 5.0}
        }
    }

@app.get("/api/v1/models/{model_name}")
async def get_model_details(model_name: str):
    models = {
        "pressure": {
            "description": "Pressure dynamics model",
            "parameters": {"C1": 200.0, "beta": 1.5, "tau_p": 30.0},
            "equation": "P = C1 * L^beta * (1 - exp(-t/tau_p))"
        },
        "temperature": {
            "description": "Temperature dynamics model",
            "parameters": {"a1": 1.5, "a2": 0.8, "tau_t": 60.0},
            "equation": "T = T0 + a1 * L + a2 * sin(t/30)"
        },
        "stress": {
            "description": "Thermal stress model", 
            "parameters": {"k_surface": 150.0, "k_bore": 180.0, "stress_limit": 231.0},
            "equation": "stress = k * L * (1 + 0.2 * sin(t/20))"
        },
        "power": {
            "description": "Power output model",
            "parameters": {"efficiency": 0.85, "response_time": 5.0},
            "equation": "power = L * efficiency * (1 - exp(-t/response_time))"
        }
    }
    
    if model_name in models:
        return models[model_name]
    else:
        raise HTTPException(status_code=404, detail="Model not found")

@app.post("/api/v1/simulate", response_model=SimulationResponse)
async def run_simulation(request: SimulationRequest):
    """Run power plant simulation"""
    
    # Generate time array
    time = np.arange(0, request.duration + request.time_step, request.time_step).tolist()
    
    # Generate load profile based on scenario type
    if request.scenario_type == "ramp":
        load_profile = np.linspace(request.initial_load, request.final_load, len(time)).tolist()
    else:  # step
        step_point = len(time) // 3
        load_profile = [request.initial_load] * step_point + [request.final_load] * (len(time) - step_point)
    
    # Pressure model
    pressure = []
    for t, load in zip(time, load_profile):
        p_val = 200.0 * (load ** 1.5) * (1 - np.exp(-t / 30.0))
        pressure.append(p_val / 200.0)  # Normalize to per unit
    
    # Temperature model  
    temperature = []
    for t, load in zip(time, load_profile):
        temp_val = request.initial_temperature + 1.5 * load * 50 + 0.8 * np.sin(t / 30) * 10
        temperature.append(float(temp_val))
    
    # Power model
    power_output = []
    if request.include_power_model:
        for t, load in zip(time, load_profile):
            power_val = load * 0.85 * (1 - np.exp(-t / 5.0))
            power_output.append(float(power_val))
    
    # Stress model
    surface_stress = []
    bore_stress = []
    if request.include_stress_model:
        for t, load in zip(time, load_profile):
            surface_val = 150.0 * load * (1 + 0.2 * np.sin(t / 20))
            bore_val = 180.0 * load * (1 + 0.15 * np.sin(t / 25))
            surface_stress.append(float(surface_val))
            bore_stress.append(float(bore_val))
    
    # Calculate metrics
    metrics = {
        "max_pressure": float(np.max(pressure)),
        "max_temperature": float(np.max(temperature)),
        "min_pressure": float(np.min(pressure)),
        "min_temperature": float(np.min(temperature)),
        "rise_time": float(time[np.argmax(np.array(pressure) > 0.9 * np.max(pressure))]) if np.max(pressure) > 0 else 0.0,
        "settling_time": float(time[-1] * 0.8),  # Simplified
        "pressure_overshoot": float((np.max(pressure) - pressure[-1]) / pressure[-1] * 100) if pressure[-1] > 0 else 0.0
    }
    
    if request.include_stress_model and surface_stress:
        metrics.update({
            "peak_stress": float(np.max(np.abs(surface_stress))),
            "max_surface_stress": float(np.max(surface_stress)),
            "max_bore_stress": float(np.max(bore_stress))
        })
    
    # Generate simulation ID
    simulation_id = f"sim_{uuid.uuid4().hex[:8]}"
    
    return SimulationResponse(
        simulation_id=simulation_id,
        time=time,
        load_profile=load_profile,
        power_output=power_output if power_output else None,
        pressure=pressure,
        temperature=temperature,
        surface_stress=surface_stress if surface_stress else None,
        bore_stress=bore_stress if bore_stress else None,
        metrics=metrics
    )

@app.get("/api/v1/backup/list")
async def list_backups():
    return {
        "total_backups": 0,
        "backups": []
    }

@app.post("/api/v1/backup/create")
async def create_backup():
    return {
        "backup_file": f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
        "created_at": datetime.now().isoformat()
    }

@app.get("/api/v1/storage/info")
async def storage_info():
    return {
        "total_simulations": 0,
        "total_storage_mb": 0.0,
        "available_storage_mb": 1000.0
    }

@app.get("/api/v1/simulations")
async def list_simulations():
    return []

# Model parameter updates
class ParameterUpdate(BaseModel):
    parameters: Dict[str, float]

@app.put("/api/v1/models/{model_name}/parameters")
async def update_model_parameters(model_name: str, update: ParameterUpdate):
    return {
        "model_name": model_name,
        "parameters": update.parameters,
        "updated_at": datetime.now().isoformat()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
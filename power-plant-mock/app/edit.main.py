from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import numpy as np
import uuid
import json
import os
from datetime import datetime

app = FastAPI(title="Power Plant Simulator API", version="1.0.0")

# ✅ ADD CORS MIDDLEWARE HERE
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

## Serve static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Serve HTML files from root
@app.get("/")
async def read_root():
    return FileResponse("static/index.html")

@app.get("/{path_name}")
async def serve_html(path_name: str):
    # Check if the requested path is an HTML file that exists
    if path_name.endswith('.html') and os.path.exists(f"static/{path_name}"):
        return FileResponse(f"static/{path_name}")
    # For other paths, try to serve from static
    try:
        return FileResponse(f"static/{path_name}")
    except:
        return {"detail": "Not Found"}

# Your existing API routes below...
@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.get("/api/v1/models")
async def get_models():
    return {"pressure": {"description": "Pressure model"}}

@app.post("/api/v1/simulate")
async def simulate():
    return {"simulation_id": "test", "status": "success"}


# Serve static files
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def read_root():
    return FileResponse("static/index.html")

# Your existing models, classes, and endpoints continue below...
# [Keep all your existing SimulationRequest, PowerPlantSimulator, etc.]

# Your existing models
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
    pressure: List[float]
    temperature: List[float]
    power_output: Optional[List[float]] = None
    surface_stress: Optional[List[float]] = None
    bore_stress: Optional[List[float]] = None
    metrics: Dict[str, float]

class ParameterUpdate(BaseModel):
    parameters: Dict[str, float]

class BackupRequest(BaseModel):
    description: str

# Your existing simulation logic
class PowerPlantSimulator:
    def __init__(self):
        self.models = {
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
    
    def simulate(self, request: SimulationRequest) -> SimulationResponse:
        # Time array
        time = np.arange(0, request.duration + request.time_step, request.time_step)
        
        # Load profile
        if request.scenario_type == "ramp":
            load_profile = request.initial_load + (request.final_load - request.initial_load) * (time / request.duration)
        else:  # step
            load_profile = np.full_like(time, request.initial_load)
            step_time = request.duration // 2
            load_profile[time >= step_time] = request.final_load
        
        # Pressure dynamics
        pressure = self._simulate_pressure(load_profile, time, request.time_step)
        
        # Temperature dynamics  
        temperature = self._simulate_temperature(load_profile, time, request.initial_temperature, request.time_step)
        
        # Power output
        power_output = None
        if request.include_power_model:
            power_output = self._simulate_power(load_profile, time, request.time_step)
        
        # Thermal stresses
        surface_stress = None
        bore_stress = None
        if request.include_stress_model:
            surface_stress, bore_stress = self._simulate_stress(temperature, load_profile)
        
        # Calculate metrics
        metrics = self._calculate_metrics(time, load_profile, pressure, temperature, surface_stress, bore_stress)
        
        # Generate simulation ID
        simulation_id = str(uuid.uuid4())
        
        return SimulationResponse(
            simulation_id=simulation_id,
            time=time.tolist(),
            load_profile=load_profile.tolist(),
            pressure=pressure.tolist(),
            temperature=temperature.tolist(),
            power_output=power_output.tolist() if power_output is not None else None,
            surface_stress=surface_stress.tolist() if surface_stress is not None else None,
            bore_stress=bore_stress.tolist() if bore_stress is not None else None,
            metrics=metrics
        )
    
    def _simulate_pressure(self, load_profile, time, time_step):
        C1 = self.models["pressure"]["parameters"]["C1"]
        beta = self.models["pressure"]["parameters"]["beta"]
        tau_p = self.models["pressure"]["parameters"]["tau_p"]
        
        pressure = np.zeros_like(time)
        pressure[0] = 0.8  # Initial pressure
        
        for i in range(1, len(time)):
            dp_dt = (C1 * load_profile[i]**beta - pressure[i-1]) / tau_p
            pressure[i] = pressure[i-1] + dp_dt * time_step
        
        return pressure
    
    def _simulate_temperature(self, load_profile, time, initial_temp, time_step):
        a1 = self.models["temperature"]["parameters"]["a1"]
        a2 = self.models["temperature"]["parameters"]["a2"]
        tau_t = self.models["temperature"]["parameters"]["tau_t"]
        
        temperature = np.zeros_like(time)
        temperature[0] = initial_temp
        
        for i in range(1, len(time)):
            dT_dt = (a1 * load_profile[i] - a2 * (temperature[i-1] - 500)) / tau_t
            temperature[i] = temperature[i-1] + dT_dt * time_step
        
        return temperature
    
    def _simulate_power(self, load_profile, time, time_step):
        efficiency = self.models["power"]["parameters"]["efficiency"]
        response_time = self.models["power"]["parameters"]["response_time"]
        
        # First order response
        power_output = np.zeros_like(time)
        power_output[0] = load_profile[0] * efficiency
        
        for i in range(1, len(time)):
            dp_dt = (load_profile[i] * efficiency - power_output[i-1]) / response_time
            power_output[i] = power_output[i-1] + dp_dt * time_step
        
        return power_output
    
    def _simulate_stress(self, temperature, load_profile):
        k_surface = self.models["stress"]["parameters"]["k_surface"]
        k_bore = self.models["stress"]["parameters"]["k_bore"]
        
        temp_gradient = np.gradient(temperature)
        surface_stress = k_surface * temp_gradient + 0.1 * load_profile * 100
        bore_stress = k_bore * temp_gradient + 0.08 * load_profile * 100
        
        return surface_stress, bore_stress
    
    def _calculate_metrics(self, time, load_profile, pressure, temperature, surface_stress, bore_stress):
        metrics = {
            "max_pressure": float(np.max(pressure)),
            "min_pressure": float(np.min(pressure)),
            "max_temperature": float(np.max(temperature)),
            "min_temperature": float(np.min(temperature)),
            "final_power": float(load_profile[-1]),
            "rise_time": float(time[np.where(load_profile >= 0.9 * load_profile[-1])[0][0]] if len(np.where(load_profile >= 0.9 * load_profile[-1])[0]) > 0 else time[-1])
        }
        
        if surface_stress is not None:
            metrics.update({
                "max_stress": float(np.max(np.abs(surface_stress))),
                "mean_stress": float(np.mean(np.abs(surface_stress))),
                "stress_margin": 231.0 - float(np.max(np.abs(surface_stress)))
            })
        
        return metrics

simulator = PowerPlantSimulator()

# Your existing endpoints with CORS now enabled
@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.get("/api/v1/models")
async def get_models():
    return simulator.models

@app.get("/api/v1/models/{model_name}")
async def get_model(model_name: str):
    if model_name not in simulator.models:
        raise HTTPException(status_code=404, detail="Model not found")
    return {
        "name": model_name,
        **simulator.models[model_name]
    }

@app.put("/api/v1/models/{model_name}/parameters")
async def update_model_parameters(model_name: str, update: ParameterUpdate):
    if model_name not in simulator.models:
        raise HTTPException(status_code=404, detail="Model not found")
    
    simulator.models[model_name]["parameters"].update(update.parameters)
    
    return {
        "message": "Parameters updated successfully",
        "model_info": simulator.models[model_name]
    }

@app.post("/api/v1/simulate")
async def run_simulation(request: SimulationRequest):
    try:
        result = simulator.simulate(request)
        
        if request.save_results:
            # Save simulation results (your existing logic)
            pass
            
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Simulation failed: {str(e)}")

@app.post("/api/v1/backup/create")
async def create_backup(backup_request: BackupRequest):
    backup_data = {
        "timestamp": datetime.now().isoformat(),
        "description": backup_request.description,
        "models": simulator.models
    }
    
    filename = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    filepath = f"data/{filename}"
    
    os.makedirs("data", exist_ok=True)
    with open(filepath, "w") as f:
        json.dump(backup_data, f, indent=2)
    
    return {
        "message": "Backup created successfully",
        "backup_file": filename,
        "filepath": filepath
    }

@app.get("/api/v1/backup/list")
async def list_backups():
    backups = []
    total_size_kb = 0
    
    if os.path.exists("data"):
        for file in os.listdir("data"):
            if file.startswith("backup_") and file.endswith(".json"):
                filepath = os.path.join("data", file)
                size_kb = os.path.getsize(filepath) / 1024
                total_size_kb += size_kb
                
                backups.append({
                    "filename": file,
                    "size_kb": round(size_kb, 2),
                    "filepath": filepath
                })
    
    return {
        "total_backups": len(backups),
        "total_storage_kb": round(total_size_kb, 2),
        "backups": backups
    }

@app.get("/api/v1/storage/info")
async def get_storage_info():
    total_simulations = 0
    total_storage_mb = 0
    
    if os.path.exists("data"):
        for file in os.listdir("data"):
            if file.endswith(".json"):
                total_simulations += 1
                total_storage_mb += os.path.getsize(os.path.join("data", file)) / (1024 * 1024)
    
    return {
        "total_simulations": total_simulations,
        "total_storage_mb": round(total_storage_mb, 2)
    }

@app.get("/api/v1/simulations")
async def get_recent_simulations():
    # Return recent simulations (your existing logic)
    return []

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
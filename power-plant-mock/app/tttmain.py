from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import numpy as np
from typing import List, Optional, Dict, Any
from datetime import timedelta
from datetime import datetime

# Import all models
from models.pressure import SteamPressureModel
from models.temperature import SteamTemperatureModel
from models.turbine_power import TurbinePowerModel
from models.stress import StressModel
from storage import storage
from utils import generate_ramp_signal, create_input_profile
from backup_service import backup_service
import importlib
import os
from model_registry import model_registry


app = FastAPI(
    title="Power Plant Dynamics API",
    description="Unified power plant dynamics simulation with consistent model architecture",
    version="4.0.0"
)

# Initialize all models with consistent pattern
pressure_model = SteamPressureModel()
temperature_model = SteamTemperatureModel()
turbine_power_model = TurbinePowerModel()
stress_model = StressModel()

# Initialize models with default parameters
pressure_model.initialize()
temperature_model.initialize()
turbine_power_model.initialize()
stress_model.initialize()

class ModelParameters(BaseModel):
    """Model parameters update request"""
    parameters: Dict[str, Any]

class SimulationRequest(BaseModel):
    initial_load: float = 0.5
    final_load: float = 1.0
    duration: float = 600.0
    time_step: float = 1.0
    scenario_type: str = "ramp"
    initial_temperature: float = 500.0
    save_results: bool = True
    include_power_model: bool = True
    include_stress_model: bool = True

class SimulationResponse(BaseModel):
    simulation_id: str
    time: List[float]
    pressure: List[float]
    temperature: List[float]
    load_profile: List[float]
    primary_temperature: List[float]
    power_output: Optional[List[float]] = None
    surface_stress: Optional[List[float]] = None
    bore_stress: Optional[List[float]] = None
    metrics: dict

class BackupRequest(BaseModel):
    description: Optional[str] = None

@app.post("/api/v1/backup/create")
async def create_backup(request: BackupRequest = None):
    """Create a backup of all model parameters"""
    models = {
        "pressure": pressure_model,
        "temperature": temperature_model,
        "turbine_power": turbine_power_model,
        "stress": stress_model
    }
    
    backup_file = backup_service.create_backup(models)
    
    return {
        "message": "Backup created successfully",
        "backup_file": backup_file,
        "timestamp": datetime.now().isoformat(),
        "description": request.description if request else "Automatic backup"
    }

@app.post("/api/v1/backup/restore/{backup_file}")
async def restore_backup(backup_file: str):
    """Restore models from backup"""
    models = {
        "pressure": pressure_model,
        "temperature": temperature_model,
        "turbine_power": turbine_power_model,
        "stress": stress_model
    }
    
    try:
        restored_count = backup_service.restore_backup(backup_file, models)
        return {
            "message": f"Restored {restored_count} models from backup",
            "backup_file": backup_file,
            "restored_models": list(models.keys())
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/v1/backup/list")
async def list_backups():
    """List all available backups"""
    backups = backup_service.list_backups()
    return {
        "backups": backups,
        "total_backups": len(backups)
    }

@app.delete("/api/v1/backup/delete/{backup_file}")
async def delete_backup(backup_file: str):
    """Delete a backup file"""
    try:
        filepath = os.path.join(backup_service.backup_path, backup_file)
        if os.path.exists(filepath):
            os.remove(filepath)
            return {"message": f"Backup {backup_file} deleted successfully"}
        else:
            raise HTTPException(status_code=404, detail="Backup file not found")
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

class ModelRegistrationRequest(BaseModel):
    model_name: str
    module_path: str
    class_name: str
    parameters: Optional[Dict[str, Any]] = None

class ModelUploadRequest(BaseModel):
    model_code: str  # Python code as string
    model_name: str
    class_name: str
    parameters: Optional[Dict[str, Any]] = None

class ModelRunRequest(BaseModel):
    initial_state: List[float]
    time_vector: List[float]
    input_vector: List[List[float]]

@app.post("/api/v1/models/register")
async def register_model_dynamically(request: ModelRegistrationRequest):
    """Register a new model dynamically without code changes"""
    try:
        # Dynamically import and instantiate
        module = importlib.import_module(request.module_path)
        model_class = getattr(module, request.class_name)
        model_instance = model_class()
        
        # Register with parameters
        model_registry.register_model(model_instance, request.parameters)
        
        return {
            "message": f"Model {request.model_name} registered successfully",
            "model_info": model_instance.get_model_info()
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to register model: {str(e)}")

@app.post("/api/v1/models/upload")
async def upload_model_dynamically(request: ModelUploadRequest):
    """Upload and register a model from Python code"""
    try:
        # Create a temporary module from the code
        temp_module_name = f"dynamic_model_{request.model_name.lower()}"
        
        # Execute the code to create the class
        exec_globals = {}
        exec(request.model_code, exec_globals)
        
        # Get the class from executed code
        model_class = exec_globals.get(request.class_name)
        if not model_class:
            raise ValueError(f"Class {request.class_name} not found in provided code")
        
        # Create instance and register
        model_instance = model_class()
        model_registry.register_model(model_instance, request.parameters)
        
        return {
            "message": f"Model {request.model_name} uploaded and registered successfully",
            "model_info": model_instance.get_model_info()
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to upload model: {str(e)}")

@app.get("/api/v1/models/registry")
async def get_registered_models():
    """Get all registered models including dynamically added ones"""
    return model_registry.list_models()

@app.post("/api/v1/models/{model_name}/run")
async def run_specific_model(model_name: str, request: ModelRunRequest):
    """Run a specific model independently"""
    try:
        result = model_registry.run_model(
            model_name, 
            request.initial_state, 
            request.time_vector, 
            request.input_vector
        )
        return {
            "model_name": model_name,
            "result": result.tolist() if hasattr(result, 'tolist') else result,
            "time_points": len(result),
            "success": True
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.delete("/api/v1/models/{model_name}/unregister")
async def unregister_model(model_name: str):
    """Remove a model from registry"""
    success = model_registry.remove_model(model_name)
    if not success:
        raise HTTPException(status_code=404, detail=f"Model {model_name} not found")
    return {"message": f"Model {model_name} unregistered successfully"}

@app.post("/api/v1/models/load-from-config")
async def load_models_from_config(config_path: str = "/app/config/model_configs.json"):
    """Load multiple models from configuration file"""
    try:
        model_registry.register_from_config(config_path)
        models = model_registry.list_models()
        return {
            "message": f"Loaded {len(models)} models from config",
            "models": models
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    
class ModelRegistrationRequest(BaseModel):
    model_name: str
    module_path: str
    class_name: str
    parameters: Optional[Dict[str, Any]] = None

class ModelRunRequest(BaseModel):
    initial_state: List[float]
    time_vector: List[float]
    input_vector: List[List[float]]

@app.post("/api/v1/models/register")
async def register_model_dynamically(request: ModelRegistrationRequest):
    """Register a new model dynamically without code changes"""
    try:
        # Dynamically import and instantiate
        module = importlib.import_module(request.module_path)
        model_class = getattr(module, request.class_name)
        model_instance = model_class()
        
        # Register with parameters
        model_registry.register_model(model_instance, request.parameters)
        
        return {
            "message": f"Model {request.model_name} registered successfully",
            "model_info": model_instance.get_model_info()
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to register model: {str(e)}")

@app.post("/api/v1/models/{model_name}/run")
async def run_specific_model(model_name: str, request: ModelRunRequest):
    """Run a specific model independently"""
    try:
        result = model_registry.run_model(
            model_name, 
            request.initial_state, 
            request.time_vector, 
            request.input_vector
        )
        return {
            "model_name": model_name,
            "result": result.tolist() if hasattr(result, 'tolist') else result,
            "time_points": len(result),
            "success": True
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.delete("/api/v1/models/{model_name}/unregister")
async def unregister_model(model_name: str):
    """Remove a model from registry"""
    success = model_registry.remove_model(model_name)
    if not success:
        raise HTTPException(status_code=404, detail=f"Model {model_name} not found")
    return {"message": f"Model {model_name} unregistered successfully"}
    
class SystemStatus(BaseModel):
    pressure_model_ready: bool
    temperature_model_ready: bool
    storage_ready: bool
    total_simulations: int

# Root endpoint - FIXED
@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Power Plant Dynamics Simulation API",
        "version": "4.0.0",
        "endpoints": {
            "documentation": "/docs",
            "health": "/health",
            "status": "/api/v1/system/status",
            "simulate": "/api/v1/simulate (POST)",
            "get_simulation": "/api/v1/simulations/{simulation_id}",
            "list_simulations": "/api/v1/simulations",
            "models": "/api/v1/models"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "models_loaded": True}

@app.get("/api/v1/system/status", response_model=SystemStatus)
async def system_status():
    """Get system status and statistics"""
    simulations = storage.list_simulations()
    return SystemStatus(
        pressure_model_ready=True,
        temperature_model_ready=True,
        storage_ready=True,
        total_simulations=len(simulations)
    )


@app.post("/api/v1/simulate", response_model=SimulationResponse)
async def run_simulation(request: SimulationRequest):
    """
    Run combined pressure and temperature dynamics simulation
    """
    try:
        # Generate time vector and load profile
        time_vector, load_profile = generate_ramp_signal(
            request.initial_load, 
            request.final_load, 
            request.duration, 
            request.time_step
        )
        
        # Create input profile
        input_vector = create_input_profile(time_vector, load_profile, request.scenario_type)
        
        # Run pressure simulation - FIX: Ensure results are flattened
        pressure_initial = [0.0]  # initial drum pressure variation
        pressure_results = pressure_model.simulate(
            pressure_initial, time_vector, 
            [[inp[0], inp[1], inp[2]] for inp in input_vector]  # dQc, dYt, L
        )
        
        # FIX: Flatten pressure results if they're 2D
        if hasattr(pressure_results, 'shape') and len(pressure_results.shape) > 1:
            pressure_results = pressure_results.flatten()
        elif isinstance(pressure_results, list) and isinstance(pressure_results[0], (list, np.ndarray)):
            pressure_results = [item[0] if isinstance(item, (list, np.ndarray)) else item for item in pressure_results]
        
        # Run temperature simulation
        temp_initial = [request.initial_temperature - 50, request.initial_temperature]  # [T_f1, T_t]
        temp_results = temperature_model.simulate(
            temp_initial, time_vector, 
            [[inp[0], inp[1], inp[3], inp[2], inp[4]] for inp in input_vector]  # dQc, dWv, dPd, L, dAd
        )
        
        # FIX: Extract temperature columns properly
        if hasattr(temp_results, 'shape') and len(temp_results.shape) > 1:
            primary_temperature = temp_results[:, 0].tolist()
            main_temperature = temp_results[:, 1].tolist()
        else:
            # Handle case where results might be structured differently
            primary_temperature = [result[0] if isinstance(result, (list, np.ndarray)) else result for result in temp_results]
            main_temperature = [result[1] if isinstance(result, (list, np.ndarray)) else result for result in temp_results]
        
        # Run turbine power simulation if requested
        power_output = None
        if request.include_power_model:
            # Extract steam flow from pressure model results
            steam_flow = []
            for i, (dQc, dYt, L, dPd, dAd) in enumerate(input_vector):
                dPt = pressure_model.alpha_p(L) * pressure_results[i] - pressure_model.alpha_y(L) * dYt
                dWv = L * dPt + dYt
                steam_flow.append(dWv)
            
            power_output = turbine_power_model.simulate_power_output(steam_flow, time_vector)
            # FIX: Ensure power_output is flat
            if hasattr(power_output, 'flatten'):
                power_output = power_output.flatten()
        
        # Run stress simulation if requested
        surface_stress = None
        bore_stress = None
        if request.include_stress_model:
            # Initialize rotor temperatures
            stress_initial = [request.initial_temperature - 100] * 6  # uniform initial temp
            stress_inputs = []
            
            for i, (dQc, dYt, L, dPd, dAd) in enumerate(input_vector):
                # Estimate steam temperature after first stage (simplified)
                Ts = main_temperature[i] - 50  # 50°C drop across first stage
                dPt = pressure_model.alpha_p(L) * pressure_results[i] - pressure_model.alpha_y(L) * dYt
                dWv = L * dPt + dYt
                stress_inputs.append([Ts, dWv, L])
            
            # Run stress model
            stress_temperatures = stress_model.simulate(stress_initial, time_vector, stress_inputs)
            
            # Calculate stresses
            surface_stress = []
            bore_stress = []
            for i in range(len(time_vector)):
                stresses = stress_model.calculate_stress(stress_temperatures[i])
                surface_stress.append(stresses['surface_stress'])
                bore_stress.append(stresses['bore_stress'])
        
        # Calculate metrics - FIX: Convert numpy types to Python native types
        metrics = {
            "max_pressure": float(np.max(pressure_results)),
            "min_pressure": float(np.min(pressure_results)),
            "max_temperature": float(np.max(main_temperature)),
            "min_temperature": float(np.min(main_temperature)),
            "pressure_overshoot": float(np.max(np.abs(pressure_results))),
            "temperature_overshoot": float(np.max(np.abs(np.array(main_temperature) - request.initial_temperature))),
        }
        
        # Add power metrics if available
        if power_output is not None:
            metrics.update({
                "max_power": float(np.max(power_output)),
                "min_power": float(np.min(power_output)),
                "power_settling_time": float(np.argmax(np.array(power_output) > 0.95 * np.max(power_output)) * request.time_step)
            })
        
        # Add stress metrics if available
        if surface_stress is not None:
            metrics.update({
                "max_surface_stress": float(np.max(np.abs(surface_stress))),
                "max_bore_stress": float(np.max(np.abs(bore_stress))),
            })
        
        # FIX: Convert all results to simple Python lists
        response_data = {
            "simulation_id": "temporary",  # Will be updated after saving
            "time": time_vector.tolist() if hasattr(time_vector, 'tolist') else list(time_vector),
            "pressure": [float(x) for x in pressure_results],
            "temperature": [float(x) for x in main_temperature],
            "primary_temperature": [float(x) for x in primary_temperature],
            "load_profile": load_profile.tolist() if hasattr(load_profile, 'tolist') else list(load_profile),
            "power_output": [float(x) for x in power_output] if power_output is not None else None,
            "surface_stress": [float(x) for x in surface_stress] if surface_stress is not None else None,
            "bore_stress": [float(x) for x in bore_stress] if bore_stress is not None else None,
            "metrics": metrics
        }
        
        # Save to storage
        simulation_id = storage.save_simulation(response_data) if request.save_results else "unsaved"
        response_data["simulation_id"] = simulation_id
        
        return SimulationResponse(**response_data)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Simulation error: {str(e)}")


@app.get("/api/v1/simulations/{simulation_id}")
async def get_simulation(simulation_id: str):
    """Retrieve simulation results by ID"""
    simulation_data = storage.load_simulation(simulation_id)
    if not simulation_data:
        raise HTTPException(status_code=404, detail="Simulation not found")
    return simulation_data

@app.get("/api/v1/simulations")
async def list_simulations():
    """List all saved simulations"""
    return storage.list_simulations()

@app.delete("/api/v1/simulations/{simulation_id}")
async def delete_simulation(simulation_id: str):
    """Delete simulation data"""
    success = storage.delete_simulation(simulation_id)
    if not success:
        raise HTTPException(status_code=404, detail="Simulation not found")
    return {"message": f"Simulation {simulation_id} deleted successfully"}

# Model management endpoints
@app.get("/api/v1/models")
async def list_models():
    """List all available models with their information"""
    models = {
        "pressure": pressure_model.get_model_info(),
        "temperature": temperature_model.get_model_info(),
        "turbine_power": turbine_power_model.get_model_info(),
        "stress": stress_model.get_model_info()
    }
    return models

@app.get("/api/v1/models/{model_name}")
async def get_model_details(model_name: str):
    """Get detailed information about a specific model"""
    models = {
        "pressure": pressure_model,
        "temperature": temperature_model,
        "turbine_power": turbine_power_model,
        "stress": stress_model
    }
    
    if model_name not in models:
        raise HTTPException(status_code=404, detail=f"Model {model_name} not found")
    
    return models[model_name].get_model_info()

@app.put("/api/v1/models/{model_name}/parameters")
async def update_model_parameters(model_name: str, params: ModelParameters):
    """Update parameters for a specific model"""
    models = {
        "pressure": pressure_model,
        "temperature": temperature_model,
        "turbine_power": turbine_power_model,
        "stress": stress_model
    }
    
    if model_name not in models:
        raise HTTPException(status_code=404, detail=f"Model {model_name} not found")
    
    models[model_name].set_parameters(**params.parameters)
    return {
        "message": f"Parameters updated for {model_name}",
        "model_info": models[model_name].get_model_info()
    }

@app.post("/api/v1/models/{model_name}/initialize")
async def initialize_model(model_name: str, params: Optional[ModelParameters] = None):
    """Re-initialize a model with new parameters"""
    models = {
        "pressure": pressure_model,
        "temperature": temperature_model,
        "turbine_power": turbine_power_model,
        "stress": stress_model
    }
    
    if model_name not in models:
        raise HTTPException(status_code=404, detail=f"Model {model_name} not found")
    
    if params:
        models[model_name].initialize(**params.parameters)
    else:
        models[model_name].initialize()
    
    return {
        "message": f"Model {model_name} initialized",
        "model_info": models[model_name].get_model_info()
    }

# Storage management endpoints
@app.get("/api/v1/storage/info")
async def get_storage_info():
    """Get storage system information and statistics"""
    return storage.get_storage_info()

@app.get("/api/v1/storage/simulations")
async def list_simulations_paginated(
    limit: int = 50,
    offset: int = 0,
    sort_by: str = "newest"
):
    """List simulations with pagination and sorting"""
    simulations = storage.list_simulations(limit=limit, offset=offset)
    
    # Apply sorting
    if sort_by == "oldest":
        simulations.sort(key=lambda x: x.get('created_at', ''))
    elif sort_by == "largest":
        simulations.sort(key=lambda x: x.get('file_size', 0), reverse=True)
    elif sort_by == "smallest":
        simulations.sort(key=lambda x: x.get('file_size', 0))
    else:  # newest (default)
        simulations.sort(key=lambda x: x.get('created_at', ''), reverse=True)
    
    return {
        "simulations": simulations,
        "pagination": {
            "limit": limit,
            "offset": offset,
            "total": len(simulations),
            "sort_by": sort_by
        }
    }

@app.delete("/api/v1/storage/cleanup")
async def cleanup_storage(
    max_age_days: int = 30,
    max_total_size_mb: int = 500
):
    """Clean up old simulations and manage storage limits"""
    result = storage.cleanup_old_simulations(
        max_age_days=max_age_days,
        max_total_size_mb=max_total_size_mb
    )
    return result

@app.get("/demo", response_class=HTMLResponse)
async def demo_page():
    """Simple demo page"""
    html_content = """
    <html>
        <head>
            <title>Power Plant Dynamics Demo</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; }
                .container { max-width: 800px; margin: 0 auto; }
                .endpoint { background: #f5f5f5; padding: 10px; margin: 10px 0; border-radius: 5px; }
                .button { background: #007bff; color: white; padding: 10px 15px; text-decoration: none; border-radius: 5px; display: inline-block; }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>🚀 Power Plant Dynamics API</h1>
                <p>This API simulates steam pressure and temperature dynamics based on Urarungroj's thesis models.</p>
                
                <h2>Quick Start:</h2>
                <div class="endpoint">
                    <strong>POST /api/v1/simulate</strong><br>
                    Run a simulation with default parameters
                </div>
                
                <div class="endpoint">
                    <strong>GET /api/v1/simulations</strong><br>
                    List all saved simulations
                </div>
                
                <div class="endpoint">
                    <strong>GET /api/v1/system/status</strong><br>
                    Check system status
                </div>
                
                <div class="endpoint">
                    <strong>GET /api/v1/models</strong><br>
                    View all available models
                </div>
                
                <p>
                    <a href="/docs" class="button">📚 View API Documentation</a>
                    <a href="/health" class="button" style="background: #28a745;">🩺 Health Check</a>
                </p>
                
                <h3>Example Usage:</h3>
                <pre>
curl -X POST "http://localhost:8000/api/v1/simulate" \\
  -H "Content-Type: application/json" \\
  -d '{
    "initial_load": 0.5,
    "final_load": 1.0,
    "duration": 300
  }'
                </pre>
            </div>
        </body>
    </html>
    """
    return html_content

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
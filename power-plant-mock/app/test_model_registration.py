import requests
import json

BASE_URL = "http://localhost:8000"

def test_model_registration():
    """Test the model registration system"""
    
    print("🧪 Testing Model Registration System...")
    
    # 1. Register existing model dynamically
    print("1. Registering water level model...")
    response = requests.post(f"{BASE_URL}/api/v1/models/register", json={
        "model_name": "water_level",
        "module_path": "models.water_level",
        "class_name": "WaterLevelModel",
        "parameters": {"drum_volume": 200.0, "time_constant": 150.0}
    })
    
    if response.status_code == 200:
        print("✅ Model registered successfully")
    
    # 2. Upload model from code
    print("2. Uploading model from code...")
    model_code = '''
import numpy as np
from typing import List
from models.base_model import BaseModel

class CustomModel(BaseModel):
    def __init__(self):
        super().__init__("custom_model", "Custom uploaded model")
    
    def initialize(self, gain: float = 1.0):
        self.parameters = {"gain": gain}
        self._initialized = True
    
    def dynamics(self, state: List[float], t: float, inputs: List[float]) -> List[float]:
        x = state[0]
        u = inputs[0]
        dx_dt = -0.1 * x + self.parameters["gain"] * u
        return [dx_dt]
'''
    
    response = requests.post(f"{BASE_URL}/api/v1/models/upload", json={
        "model_name": "custom_model",
        "class_name": "CustomModel",
        "model_code": model_code,
        "parameters": {"gain": 2.0}
    })
    
    if response.status_code == 200:
        print("✅ Model uploaded successfully")
    
    # 3. List all registered models
    print("3. Listing registered models...")
    response = requests.get(f"{BASE_URL}/api/v1/models/registry")
    if response.status_code == 200:
        models = response.json()
        print(f"📊 Registered models: {len(models)}")
        for model in models:
            print(f"   - {model['name']}: {model['description']}")
    
    # 4. Run a specific model
    print("4. Running custom model...")
    response = requests.post(f"{BASE_URL}/api/v1/models/custom_model/run", json={
        "initial_state": [0.0],
        "time_vector": [0, 1, 2, 3, 4, 5],
        "input_vector": [[0.1], [0.2], [0.3], [0.4], [0.5], [0.6]]
    })
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Model executed: {result['time_points']} data points")
    
    # 5. Unregister model
    print("5. Unregistering custom model...")
    response = requests.delete(f"{BASE_URL}/api/v1/models/custom_model/unregister")
    if response.status_code == 200:
        print("✅ Model unregistered")

if __name__ == "__main__":
    test_model_registration()
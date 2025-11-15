import importlib
import inspect
from typing import Dict, Any, List, Optional
from models.base_model import BaseModel

class ModelRegistry:
    """Dynamic model registry for adding models without code changes"""
    
    def __init__(self):
        self._models: Dict[str, BaseModel] = {}
        self._model_configs: Dict[str, Dict] = {}
    
    def register_model(self, model: BaseModel, config: Dict[str, Any] = None):
        """Register a new model dynamically"""
        model_name = model.name
        
        if model_name in self._models:
            print(f"⚠️ Model {model_name} already registered, overwriting...")
        
        self._models[model_name] = model
        self._model_configs[model_name] = config or {}
        
        # Auto-initialize the model
        if not model._initialized:
            model.initialize()
        
        print(f"✅ Model registered: {model_name}")
    
    def register_from_config(self, config_path: str):
        """Register models from a JSON configuration file"""
        import json
        try:
            with open(config_path, 'r') as f:
                configs = json.load(f)
            
            for model_config in configs.get('models', []):
                self._register_from_dict(model_config)
                
        except Exception as e:
            print(f"❌ Error loading model config: {e}")
    
    def _register_from_dict(self, model_config: Dict[str, Any]):
        """Register a model from configuration dictionary"""
        try:
            module_path = model_config['module']
            class_name = model_config['class']
            parameters = model_config.get('parameters', {})
            
            # Dynamically import and instantiate
            module = importlib.import_module(module_path)
            model_class = getattr(module, class_name)
            model_instance = model_class()
            
            self.register_model(model_instance, parameters)
            
        except Exception as e:
            print(f"❌ Failed to register model {model_config.get('name', 'unknown')}: {e}")
    
    def get_model(self, model_name: str) -> Optional[BaseModel]:
        """Get a registered model by name"""
        return self._models.get(model_name)
    
    def list_models(self) -> List[Dict[str, Any]]:
        """List all registered models"""
        models_info = []
        for name, model in self._models.items():
            info = model.get_model_info()
            info['config'] = self._model_configs.get(name, {})
            models_info.append(info)
        return models_info
    
    def run_model(self, model_name: str, initial_state: List[float], 
                  time_vector: List[float], input_vector: List[List[float]]) -> Any:
        """Run a specific model"""
        model = self.get_model(model_name)
        if not model:
            raise ValueError(f"Model {model_name} not found")
        
        return model.simulate(initial_state, time_vector, input_vector)
    
    def remove_model(self, model_name: str) -> bool:
        """Remove a model from registry"""
        if model_name in self._models:
            del self._models[model_name]
            del self._model_configs[model_name]
            print(f"✅ Model removed: {model_name}")
            return True
        return False

# Global registry instance
model_registry = ModelRegistry()
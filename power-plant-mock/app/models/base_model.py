from abc import ABC, abstractmethod
import numpy as np
from scipy.integrate import odeint
from typing import List, Any, Dict, Optional

class BaseModel(ABC):
    """Base class for all power plant models with common functionality"""
    
    def __init__(self, name: str, description: str = ""):
        self.name = name
        self.description = description
        self.parameters: Dict[str, Any] = {}
        self._initialized = False
    
    @abstractmethod
    def dynamics(self, state: List[float], t: float, inputs: List[float]) -> List[float]:
        """Define the model dynamics - to be implemented by subclasses"""
        pass
    
    def initialize(self, **kwargs):
        """Initialize model with parameters"""
        self.parameters.update(kwargs)
        self._initialized = True
    
    def simulate(self, initial_state: List[float], time_vector: np.ndarray, 
                 input_vector: List[List[float]]) -> np.ndarray:
        """Standard simulation method for all models"""
        if not self._initialized:
            self.initialize()  # Initialize with defaults
        
        def model_wrapper(state, t):
            idx = min(len(time_vector)-1, int(t / (time_vector[1] - time_vector[0])))
            inputs = input_vector[idx]
            return self.dynamics(state, t, inputs)
        
        solution = odeint(model_wrapper, initial_state, time_vector)
        return solution
    
    def get_parameters(self) -> Dict[str, Any]:
        """Return model parameters"""
        return self.parameters.copy()
    
    def set_parameters(self, **kwargs):
        """Update model parameters"""
        self.parameters.update(kwargs)
    
    def validate_inputs(self, inputs: List[float]) -> bool:
        """Validate input parameters - can be overridden by subclasses"""
        return len(inputs) > 0
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get model information"""
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters,
            "initialized": self._initialized
        }
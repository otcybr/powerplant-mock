import numpy as np
from typing import List
from .base_model import BaseModel

class TemplateModel(BaseModel):
    """Template for creating new models"""
    
    def __init__(self):
        super().__init__("template_model", "Template model for demonstration")
    
    def initialize(self, param1: float = 1.0, param2: float = 2.0):
        self.parameters = {
            'param1': param1,
            'param2': param2
        }
        self._initialized = True
    
    def dynamics(self, state: List[float], t: float, inputs: List[float]) -> List[float]:
        """Define your model dynamics here"""
        x = state[0]
        input1, input2 = inputs
        
        # Example dynamics: dx/dt = -param1*x + param2*input1
        dx_dt = -self.parameters['param1'] * x + self.parameters['param2'] * input1
        
        return [dx_dt]
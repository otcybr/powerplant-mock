import numpy as np
from typing import List
from .base_model import BaseModel

class SteamPressureModel(BaseModel):
    """
    Low-order steam pressure dynamics model based on Urarungroj's thesis
    Section 2.1.1 Steam Pressure Dynamics
    """
    
    def __init__(self):
        super().__init__(
            name="steam_pressure",
            description="Steam pressure dynamics model with load-dependent parameters"
        )
    
    def initialize(self, C1: float = 272.7, beta: float = 1.0):
        """Initialize pressure model parameters"""
        self.parameters = {
            'C1': C1,        # evaporator energy capacitance (seconds)
            'beta': beta,    # power-steam flow coefficient
        }
        self._initialized = True
    
    def alpha_p(self, L: float) -> float:
        """Pressure coefficient (equation 15)"""
        return 1.0 / (1.0 + 0.1 * L**2)
    
    def alpha_y(self, L: float) -> float:
        """Valve admittance coefficient (equation 15-a)"""
        return (0.1 * L) / (1.0 + 0.1 * L**2)
    
    def dynamics(self, state: List[float], t: float, inputs: List[float]) -> List[float]:
        """
        Steam pressure dynamic model (Figure 2.2)
        state: [dPd] - drum pressure variation
        inputs: [dQc, dYt, L] - boiler heat, valve admittance, load
        """
        if not self.validate_inputs(inputs):
            return [0.0]
            
        dPd = state[0]
        dQc, dYt, L = inputs
        
        # Steam flow variation (equation 16-a)
        dPt = self.alpha_p(L) * dPd - self.alpha_y(L) * dYt
        dWv = L * dPt + dYt
        
        # Drum power variation (equation 18)
        dPg = self.parameters['beta'] * dWv
        
        # Drum pressure derivative (equation 17)
        dPd_dt = (1.0 / self.parameters['C1']) * (dQc - dPg)
        
        return [dPd_dt]
    
    def validate_inputs(self, inputs: List[float]) -> bool:
        """Validate pressure model inputs"""
        if len(inputs) != 3:
            return False
        dQc, dYt, L = inputs
        return L > 0  # Load must be positive
    
    def calculate_steam_flow(self, dPd: float, dYt: float, L: float) -> float:
        """Calculate steam flow from pressure and valve position"""
        dPt = self.alpha_p(L) * dPd - self.alpha_y(L) * dYt
        return L * dPt + dYt
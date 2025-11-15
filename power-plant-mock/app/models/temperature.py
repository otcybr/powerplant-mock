import numpy as np
from typing import List, Tuple
from .base_model import BaseModel

class SteamTemperatureModel(BaseModel):
    """
    Low-order steam temperature dynamics model based on Urarungroj's thesis
    Section 2.1.3 Steam Temperature Dynamics
    """
    
    def __init__(self):
        super().__init__(
            name="steam_temperature", 
            description="Steam temperature dynamics with superheater and attemperator models"
        )
    
    def initialize(self, a1: float = 1.5, a2: float = 1.3, base_temp: float = 500.0):
        """Initialize temperature model parameters"""
        self.parameters = {
            'a1': a1,                    # heat transfer exponent for primary superheater
            'a2': a2,                    # heat transfer exponent for final superheater
            'base_temperature': base_temp, # base operating temperature (°C)
            'pressure_temp_coeff': 70.0,  # °C per unit pressure
            'spray_effectiveness': 100.0  # temperature drop per unit spray area
        }
        self._initialized = True
    
    def tau_m1(self, L: float) -> float:
        """Primary superheater time constant"""
        return 250.0 / max(L, 0.1)  # seconds, avoid division by zero
    
    def tau_m2(self, L: float) -> float:
        """Final superheater time constant"""
        return 60.0 / max(L, 0.1)  # seconds, avoid division by zero
    
    def mu_1(self, L: float) -> float:
        """Primary superheater parameter"""
        return 70.0 * L**(self.parameters['a1'] - 2)
    
    def mu_2(self, L: float) -> float:
        """Final superheater parameter"""
        return 50.0 * L**(self.parameters['a2'] - 2)
    
    def dynamics(self, state: List[float], t: float, inputs: List[float]) -> List[float]:
        """
        Steam temperature dynamic model (Figure 2.4)
        state: [T_f1, T_t] - SH1 outlet temp, throttle temp
        inputs: [dQc, dWv, dPd, L, dAd] - heat, steam flow, drum pressure, load, spray valve
        """
        if not self.validate_inputs(inputs):
            return [0.0, 0.0]
            
        T_f1, T_t = state
        dQc, dWv, dPd, L, dAd = inputs
        
        # Saturated temperature effect from drum pressure
        dTs = self.parameters['pressure_temp_coeff'] * dPd
        
        # Primary superheater dynamics (equation 33)
        dT_f1_dt = (1.0 / self.tau_m1(L)) * (
            self.mu_1(L) * (self.parameters['a1'] * dQc - dWv) + dTs - T_f1
        )
        
        # Desuperheater effect (equation 41 simplified)
        T_i2 = 0.8 * T_f1 - self.parameters['spray_effectiveness'] * dAd
        
        # Final superheater dynamics (equation 34)
        dT_t_dt = (1.0 / self.tau_m2(L)) * (
            self.mu_2(L) * (self.parameters['a2'] * dQc - dWv) + T_i2 - T_t
        )
        
        return [dT_f1_dt, dT_t_dt]
    
    def validate_inputs(self, inputs: List[float]) -> bool:
        """Validate temperature model inputs"""
        if len(inputs) != 5:
            return False
        dQc, dWv, dPd, L, dAd = inputs
        return L > 0 and dAd >= 0  # Load must be positive, spray non-negative
    
    def estimate_steady_state(self, L: float, dQc: float = 0.0) -> Tuple[float, float]:
        """Estimate steady-state temperatures for given load"""
        T_f1_ss = self.parameters['base_temperature'] - 50 + 20 * L
        T_t_ss = self.parameters['base_temperature'] + 10 * L
        return T_f1_ss, T_t_ss
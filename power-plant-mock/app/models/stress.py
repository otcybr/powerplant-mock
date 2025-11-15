import numpy as np
from typing import List, Dict
from .base_model import BaseModel

class StressModel(BaseModel):
    """
    Thermal Stress Dynamics Model based on Urarungroj's thesis
    Section 2.2 Thermal Stress Dynamics
    """
    
    def __init__(self):
        super().__init__(
            name="thermal_stress",
            description="Thermal stress dynamics model for turbine rotor"
        )
    
    def initialize(self):
        """Initialize stress model parameters"""
        # Model parameters for HP turbine rotor (from Section 2.2.5)
        self.parameters = {
            'E': 1.65e5,      # modulus of elasticity (MPa)
            'alpha': 1.4346e-5,  # thermal expansion coefficient (m/m°C)
            'nu': 0.3,        # Poisson's ratio
            'R1': 0.035,      # inside radius (m)
            'R6': 0.3305,     # outside radius (m)
            'n_cylinders': 6  # number of virtual cylinders
        }
        self._initialized = True
    
    def dynamics(self, state: List[float], t: float, inputs: List[float]) -> List[float]:
        """
        Thermal stress dynamics (Figure 2.10)
        state: [T1, T2, T3, T4, T5, T6] - rotor temperatures
        inputs: [Ts, Wv, L] - steam temp, steam flow, load
        """
        if not self.validate_inputs(inputs):
            return [0.0] * 6
            
        Ts, Wv, L = inputs
        T1, T2, T3, T4, T5, T6 = state
        
        # Heat transfer coefficient (equation 42)
        h_f = 0.007 * (Wv ** 0.8)
        
        # Simplified temperature dynamics (from equations 56-a, 57-a, 58-a)
        # This is a simplified version - full implementation would use the matrices from Section 2.2.5
        
        # Rotor surface temperature dynamics
        dT6_dt = 0.01 * (Ts - T6) + 0.005 * h_f * (Ts - T6)
        
        # Internal temperatures (simplified conduction)
        dT5_dt = 0.008 * (T6 - T5) + 0.002 * (T4 - T5)
        dT4_dt = 0.008 * (T5 - T4) + 0.002 * (T3 - T4)
        dT3_dt = 0.008 * (T4 - T3) + 0.002 * (T2 - T3)
        dT2_dt = 0.008 * (T3 - T2) + 0.002 * (T1 - T2)
        dT1_dt = 0.01 * (T2 - T1)  # bore temperature
        
        return [dT1_dt, dT2_dt, dT3_dt, dT4_dt, dT5_dt, dT6_dt]
    
    def validate_inputs(self, inputs: List[float]) -> bool:
        """Validate stress model inputs"""
        return len(inputs) == 3
    
    def calculate_stress(self, temperatures: List[float]) -> Dict[str, float]:
        """
        Calculate thermal stresses (equations 53-b, 54-b)
        """
        if len(temperatures) != 6:
            return {'surface_stress': 0.0, 'bore_stress': 0.0, 'average_temperature': 0.0}
            
        T1, T2, T3, T4, T5, T6 = temperatures
        
        # Rotor average temperature (simplified from equation 59-a)
        T_avg = (T1 + 2*T2 + 2*T3 + 2*T4 + 2*T5 + T6) / 10
        
        # Stress at rotor surface (equation 53-a)
        sigma_s = (self.parameters['E'] * self.parameters['alpha'] / 
                  (1 - self.parameters['nu'])) * (T_avg - T6)
        
        # Stress at rotor bore (equation 54-a)
        sigma_b = (self.parameters['E'] * self.parameters['alpha'] / 
                  (1 - self.parameters['nu'])) * (T_avg - T1)
        
        return {
            'surface_stress': sigma_s,
            'bore_stress': sigma_b,
            'average_temperature': T_avg
        }
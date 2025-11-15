import numpy as np
from typing import List
from .base_model import BaseModel

class TurbinePowerModel(BaseModel):
    """
    Turbine Power Dynamics Model based on Urarungroj's thesis
    Section 2.1.2 Turbine Power Dynamics
    """
    
    def __init__(self):
        super().__init__(
            name="turbine_power",
            description="Turbine power generation model with HP and LP sections"
        )
    
    def initialize(self, T_r: float = 10.0, P_HP_ratio: float = 0.35, P_LP_ratio: float = 0.65):
        """Initialize power model parameters"""
        self.parameters = {
            'T_r': T_r,              # reheater time constant (seconds)
            'P_HP_ratio': P_HP_ratio,  # HP turbine power ratio
            'P_LP_ratio': P_LP_ratio   # LP turbine power ratio
        }
        self._initialized = True
    
    def dynamics(self, state: List[float], t: float, inputs: List[float]) -> List[float]:
        """
        Turbine power dynamics (Figure 2.3)
        state: [P_HP, P_LP] - HP and LP power components
        inputs: [dWv, L] - steam flow variation, load
        """
        if not self.validate_inputs(inputs):
            return [0.0, 0.0]
            
        dWv, L = inputs
        P_HP, P_LP = state
        
        # High pressure turbine power (instantaneous)
        dP_HP_dt = (self.parameters['P_HP_ratio'] * dWv - P_HP) / 1.0  # fast dynamics
        
        # Low pressure turbine power (with reheater delay)
        dP_LP_dt = (self.parameters['P_LP_ratio'] * dWv - P_LP) / self.parameters['T_r']
        
        return [dP_HP_dt, dP_LP_dt]
    
    def validate_inputs(self, inputs: List[float]) -> bool:
        """Validate power model inputs"""
        return len(inputs) == 2
    
    def simulate_power_output(self, steam_flow_profile: List[float], time_vector: np.ndarray) -> np.ndarray:
        """Convenience method for direct power calculation"""
        if not self._initialized:
            self.initialize()
            
        power_output = np.zeros_like(steam_flow_profile)
        P_LP = 0.0
        
        for i, dWv in enumerate(steam_flow_profile):
            # HP power (instantaneous)
            P_HP = self.parameters['P_HP_ratio'] * dWv
            
            # LP power (first-order lag)
            if i > 0:
                dt = time_vector[i] - time_vector[i-1]
                P_LP = P_LP + (self.parameters['P_LP_ratio'] * dWv - P_LP) * dt / self.parameters['T_r']
            else:
                P_LP = self.parameters['P_LP_ratio'] * dWv
            
            power_output[i] = P_HP + P_LP
        
        return power_output
    
    def calculate_efficiency(self, power_output: float, steam_flow: float, L: float) -> float:
        """Calculate turbine efficiency (simplified)"""
        base_efficiency = 0.85
        load_factor = 0.9 + 0.1 * L  # Efficiency improves with load
        return base_efficiency * load_factor
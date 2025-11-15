import numpy as np
from typing import Tuple, List

def generate_ramp_signal(initial_value: float, final_value: float, duration: float, time_step: float) -> Tuple[np.ndarray, np.ndarray]:
    """Generate ramp signal for load changes"""
    time_vector = np.arange(0, duration, time_step)
    signal = np.linspace(initial_value, final_value, len(time_vector))
    return time_vector, signal

def generate_step_signal(initial_value: float, final_value: float, switch_time: float, duration: float, time_step: float) -> Tuple[np.ndarray, np.ndarray]:
    """Generate step signal for disturbance testing"""
    time_vector = np.arange(0, duration, time_step)
    signal = np.full_like(time_vector, initial_value)
    signal[time_vector >= switch_time] = final_value
    return time_vector, signal

def create_input_profile(time_vector: np.ndarray, load_profile: np.ndarray, scenario_type: str = "ramp") -> List[list]:
    """Create input profile based on scenario type"""
    input_vector = []
    
    for t, L in zip(time_vector, load_profile):
        if scenario_type == "ramp":
            # Ramp scenario inputs
            dQc = 0.1 * (L - load_profile[0])  # proportional to load change
            dYt = 0.05 * (L - load_profile[0])  # valve admittance change
            dPd = 0.01 * np.sin(0.1 * t)  # small oscillations
            dAd = 0.0  # no spray initially
            
        elif scenario_type == "step":
            # Step response scenario
            dQc = 0.1 if t > len(time_vector)/4 * (time_vector[1] - time_vector[0]) else 0.0
            dYt = 0.05
            dPd = 0.02 * np.cos(0.05 * t)
            dAd = 0.01 if t > len(time_vector)/2 * (time_vector[1] - time_vector[0]) else 0.0
            
        else:  # default
            dQc = 0.05
            dYt = 0.02
            dPd = 0.01
            dAd = 0.0
        
        input_vector.append([dQc, dYt, L, dPd, dAd])
    
    return input_vector
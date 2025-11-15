// Global configuration and constants
const colors = {
    load: '#3498db',
    power: '#e74c3c',
    pressure: '#9b59b6',
    temperature: '#e67e22',
    surfaceStress: '#2ecc71',
    boreStress: '#f39c12',
    stressLimit: '#e74c3c',
    safetyMargin: '#95a5a6',
    loadReference: '#34495e'
};

// Chart instances storage
const charts = {};

// Default parameters
const defaultParameters = {
    simulation: {
        initial_load: 0.4,
        final_load: 0.9,
        duration: 300,
        time_step: 1.0,
        scenario_type: 'ramp',
        initial_temperature: 500,
        include_power_model: true,
        include_stress_model: true,
        save_results: false
    },
    advanced: {
        pressure: { C1: 200.0, beta: 1.5, tau_p: 30.0 },
        temperature: { a1: 1.5, a2: 0.8, tau_t: 60.0 },
        stress: { k_surface: 150.0, k_bore: 180.0, stress_limit: 231.0, safety_margin: 15.0 },
        power: { efficiency: 0.85, response_time: 5.0 }
    }
};
// Simulation engine and data management

// Convert API data format to uPlot format
function convertAPIDataToUPlot(apiData) {
    return {
        time: apiData.time || [],
        load: apiData.load_profile || [],
        power: apiData.power_output || [],
        pressure: apiData.pressure || [],
        temperature: apiData.temperature || [],
        surface_stress: apiData.surface_stress || [],
        bore_stress: apiData.bore_stress || []
    };
}

// Generate sample data for initial display
function generateSampleData() {
    const duration = 300;
    const timeStep = 1;
    const time = [];
    const load = [];
    const pressure = [];
    const temperature = [];
    const surface_stress = [];
    const bore_stress = [];
    
    for (let t = 0; t <= duration; t += timeStep) {
        time.push(t);
        
        // Realistic ramp load profile
        const loadVal = 0.4 + (0.5 * (t / duration));
        load.push(loadVal);
        
        // Realistic pressure dynamics with overshoot
        const pressureVal = 0.8 + (0.3 * loadVal) * (1 + 0.1 * Math.exp(-t/50)) + 0.05 * Math.sin(t/30);
        pressure.push(Math.min(1.2, pressureVal));
        
        // Realistic temperature response
        const tempVal = 500 + (45 * loadVal) * (1 - Math.exp(-t/80)) + 8 * Math.sin(t/40);
        temperature.push(tempVal);
        
        // Stress calculations
        const stressBase = 100 + 80 * loadVal;
        const stressDynamic = 30 * Math.sin(t/25);
        surface_stress.push(stressBase + stressDynamic);
        bore_stress.push(stressBase * 0.9 + stressDynamic * 0.8);
    }
    
    return {
        time: time,
        load: load,
        power: load.map(l => l * 0.92 + 0.02 * Math.random()),
        pressure: pressure,
        temperature: temperature,
        surface_stress: surface_stress,
        bore_stress: bore_stress
    };
}

// Generate preview data based on current parameters
function generatePreviewData(simulationParams, advancedParams) {
    const {
        initial_load, final_load, duration, time_step, 
        scenario_type, initial_temperature,
        include_power_model, include_stress_model
    } = simulationParams;
    
    const time = [];
    const load_profile = [];
    const pressure = [];
    const temperature = [];
    const power_output = [];
    
    // Generate time array
    for (let t = 0; t <= duration; t += time_step) {
        time.push(t);
        
        // Generate load profile based on scenario type
        let load;
        if (scenario_type === 'ramp') {
            load = initial_load + (final_load - initial_load) * (t / duration);
        } else { 
            const step_time = duration / 2;
            load = t < step_time ? initial_load : final_load;
        }
        load_profile.push(load);
        
        // Simulate pressure dynamics (simplified for preview)
        let p;
        if (t === 0) {
            p = 0.8;
        } else {
            const prev_p = pressure[pressure.length - 1];
            const target_pressure = 0.8 + 0.3 * load;
            const dp_dt = (target_pressure - prev_p) / 30.0;
            p = prev_p + dp_dt * time_step;
        }
        pressure.push(Math.min(1.2, Math.max(0.7, p)));
        
        // Simulate temperature dynamics (simplified for preview)
        let temp;
        if (t === 0) {
            temp = initial_temperature;
        } else {
            const prev_temp = temperature[temperature.length - 1];
            const target_temp = 500 + 50 * load;
            const dT_dt = (target_temp - prev_temp) / 60.0;
            temp = prev_temp + dT_dt * time_step;
        }
        temperature.push(Math.max(480, Math.min(600, temp)));
        
        // Simulate power output if enabled
        if (include_power_model) {
            let power;
            if (t === 0) {
                power = load * 0.85;
            } else {
                const prev_power = power_output[power_output.length - 1];
                const target_power = load * 0.85;
                const dpow_dt = (target_power - prev_power) / 5.0;
                power = prev_power + dpow_dt * time_step;
            }
            power_output.push(power);
        }
    }
    
    return {
        time,
        load: load_profile,
        power: include_power_model ? power_output : [],
        pressure,
        temperature,
        surface_stress: [],
        bore_stress: []
    };
}

// Advanced simulation engine
function simulatePowerPlant(params, advancedParams) {
    const time = [];
    const load_profile = [];
    const pressure = [];
    const temperature = [];
    const power_output = [];
    const surface_stress = [];
    const bore_stress = [];
    
    const {
        initial_load, final_load, duration, time_step, 
        scenario_type, initial_temperature,
        include_power_model, include_stress_model
    } = params;
    
    const {
        pressure: pressureParams,
        temperature: tempParams,
        stress: stressParams,
        power: powerParams
    } = advancedParams;
    
    // Generate time array
    for (let t = 0; t <= duration; t += time_step) {
        time.push(t);
        
        // Generate load profile based on scenario type
        let load;
        if (scenario_type === 'ramp') {
            load = initial_load + (final_load - initial_load) * (t / duration);
        } else {
            const step_time = duration / 2;
            load = t < step_time ? initial_load : final_load;
        }
        load_profile.push(load);
        
        // Simulate pressure dynamics
        let p;
        if (t === 0) {
            p = 0.8;
        } else {
            const prev_p = pressure[pressure.length - 1];
            const dp_dt = (pressureParams.C1 * Math.pow(load, pressureParams.beta) - prev_p) / pressureParams.tau_p;
            p = prev_p + dp_dt * time_step;
        }
        pressure.push(p);
        
        // Simulate temperature dynamics
        let temp;
        if (t === 0) {
            temp = initial_temperature;
        } else {
            const prev_temp = temperature[temperature.length - 1];
            const dT_dt = (tempParams.a1 * load - tempParams.a2 * (prev_temp - 500)) / tempParams.tau_t;
            temp = prev_temp + dT_dt * time_step;
        }
        temperature.push(temp);
        
        // Simulate power output if enabled
        if (include_power_model) {
            let power;
            if (t === 0) {
                power = load * powerParams.efficiency;
            } else {
                const prev_power = power_output[power_output.length - 1];
                const dpow_dt = (load * powerParams.efficiency - prev_power) / powerParams.response_time;
                power = prev_power + dpow_dt * time_step;
            }
            power_output.push(power);
        }
        
        // Simulate stresses if enabled
        if (include_stress_model && t > 0) {
            const temp_gradient = (temperature[temperature.length - 1] - temperature[temperature.length - 2]) / time_step;
            const surface_stress_val = stressParams.k_surface * temp_gradient + 0.1 * load * 100;
            const bore_stress_val = stressParams.k_bore * temp_gradient + 0.08 * load * 100;
            
            surface_stress.push(surface_stress_val);
            bore_stress.push(bore_stress_val);
        } else if (include_stress_model) {
            surface_stress.push(100);
            bore_stress.push(90);
        }
    }
    
    // Calculate metrics
    const metrics = {
        max_pressure: Math.max(...pressure),
        min_pressure: Math.min(...pressure),
        max_temperature: Math.max(...temperature),
        min_temperature: Math.min(...temperature),
        final_power: include_power_model ? power_output[power_output.length - 1] : final_load,
        rise_time: time.find(t => load_profile[Math.round(t/time_step)] >= 0.9 * final_load) || duration,
        max_stress: include_stress_model ? Math.max(...surface_stress.map(s => Math.abs(s))) : 0,
        mean_stress: include_stress_model ? surface_stress.reduce((a, b) => a + Math.abs(b), 0) / surface_stress.length : 0,
        stress_margin: include_stress_model ? stressParams.stress_limit - Math.max(...surface_stress.map(s => Math.abs(s))) : 0
    };
    
    return {
        simulation_id: 'sim_' + Date.now(),
        time,
        load_profile,
        pressure,
        temperature,
        power_output: include_power_model ? power_output : null,
        surface_stress: include_stress_model ? surface_stress : null,
        bore_stress: include_stress_model ? bore_stress : null,
        metrics
    };
}
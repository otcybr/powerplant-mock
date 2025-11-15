// Parameter management functions

// Get simulation parameters
function getSimulationParameters() {
    const params = {
        initial_load: parseFloat(document.getElementById('initialLoad').value),
        final_load: parseFloat(document.getElementById('finalLoad').value),
        duration: parseInt(document.getElementById('duration').value),
        time_step: parseFloat(document.getElementById('timeStep').value),
        scenario_type: document.getElementById('scenarioType').value,
        initial_temperature: parseFloat(document.getElementById('initialTemp').value),
        include_power_model: document.getElementById('includePower').checked,
        include_stress_model: document.getElementById('includeStress').checked,
        save_results: document.getElementById('saveResults').checked
    };
    
    console.log('🔧 getSimulationParameters() returned:', params);
    return params;
}

// Get advanced parameters
function getAdvancedParameters() {
    return {
        pressure: {
            C1: parseFloat(document.getElementById('pressureC1').value),
            beta: parseFloat(document.getElementById('pressureBeta').value),
            tau_p: parseFloat(document.getElementById('pressureTau').value)
        },
        temperature: {
            a1: parseFloat(document.getElementById('tempA1').value),
            a2: parseFloat(document.getElementById('tempA2').value),
            tau_t: parseFloat(document.getElementById('tempTau').value)
        },
        stress: {
            k_surface: parseFloat(document.getElementById('stressKSurface').value),
            k_bore: parseFloat(document.getElementById('stressKBore').value),
            stress_limit: parseFloat(document.getElementById('stressLimit').value),
            safety_margin: parseFloat(document.getElementById('safetyMargin').value)
        },
        power: {
            efficiency: parseFloat(document.getElementById('powerEfficiency').value),
            response_time: parseFloat(document.getElementById('powerResponseTime').value)
        }
    };
}

// Update model parameters via API
async function updateModelParameters() {
    const advancedParams = getAdvancedParameters();
    
    try {
        // Update pressure model
        await fetch('/api/v1/models/pressure/parameters', {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ parameters: advancedParams.pressure })
        });
        
        // Update temperature model
        await fetch('/api/v1/models/temperature/parameters', {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ parameters: advancedParams.temperature })
        });
        
        // Update stress model
        await fetch('/api/v1/models/stress/parameters', {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ parameters: advancedParams.stress })
        });
        
        // Update power model
        await fetch('/api/v1/models/power/parameters', {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ parameters: advancedParams.power })
        });
        
        console.log('✅ All model parameters updated successfully');
        
    } catch (error) {
        console.error('Failed to update model parameters:', error);
        showNotification('Failed to update model parameters', 'error');
    }
}

// Initialize advanced parameter listeners
function initializeParameterListeners() {
    const advancedInputs = [
        'pressureC1', 'pressureBeta', 'pressureTau',
        'tempA1', 'tempA2', 'tempTau',
        'stressKSurface', 'stressKBore', 'stressLimit', 'safetyMargin',
        'powerEfficiency', 'powerResponseTime'
    ];
    
    advancedInputs.forEach(inputId => {
        const inputElement = document.getElementById(inputId);
        if (inputElement) {
            inputElement.addEventListener('change', function() {
                console.log(`Parameter ${inputId} changed to: ${this.value}`);
                updateModelParameters();
            });
        }
    });
    
    console.log('✅ Advanced parameter listeners initialized');
}

// Initialize simulation parameter listeners
function initializeSimulationParameterListeners() {
    console.log('🔄 Initializing simulation parameter listeners...');
    
    // Basic simulation parameters
    const simulationInputs = [
        'initialLoad', 'finalLoad', 'duration', 'timeStep', 
        'scenarioType', 'initialTemp'
    ];
    
    simulationInputs.forEach(inputId => {
        const inputElement = document.getElementById(inputId);
        if (inputElement) {
            inputElement.addEventListener('change', function() {
                console.log(`📊 Simulation parameter changed: ${inputId} = ${this.value}`);
                updatePreviewCharts();
            });
            
            // Also listen for input events for real-time updates
            inputElement.addEventListener('input', function() {
                if (this.type === 'number' || this.type === 'range') {
                    console.log(`📊 Simulation parameter updating: ${inputId} = ${this.value}`);
                    updatePreviewCharts();
                }
            });
        }
    });
    
    // Checkbox parameters
    const checkboxInputs = ['includePower', 'includeStress'];
    
    checkboxInputs.forEach(inputId => {
        const inputElement = document.getElementById(inputId);
        if (inputElement) {
            inputElement.addEventListener('change', function() {
                console.log(`📊 Checkbox changed: ${inputId} = ${this.checked}`);
                updatePreviewCharts();
            });
        }
    });
    
    console.log('✅ Simulation parameter listeners initialized');
}

// Update preview charts with current parameters
function updatePreviewCharts() {
    console.log('🔄 Updating preview charts...');
    
    const simulationParams = getSimulationParameters();
    const advancedParams = getAdvancedParameters();
    
    console.log('📊 Current simulation parameters:', simulationParams);
    
    // Generate preview data based on current parameters
    const previewData = generatePreviewData(simulationParams, advancedParams);
    
    console.log('📊 Preview data generated:', {
        timePoints: previewData.time.length,
        loadPoints: previewData.load.length,
        scenarioType: simulationParams.scenario_type
    });
    
    // Update only the overview charts for real-time preview
    try {
        initializeLoadPowerChart(previewData);
        initializePressureTempChart(previewData);
        console.log('✅ Preview charts updated successfully');
    } catch (error) {
        console.error('❌ Failed to update preview charts:', error);
    }
}

// Reset all parameters to defaults
function resetAllParameters() {
    // Reset basic parameters
    document.getElementById('initialLoad').value = defaultParameters.simulation.initial_load;
    document.getElementById('finalLoad').value = defaultParameters.simulation.final_load;
    document.getElementById('duration').value = defaultParameters.simulation.duration;
    document.getElementById('timeStep').value = defaultParameters.simulation.time_step;
    document.getElementById('scenarioType').value = defaultParameters.simulation.scenario_type;
    document.getElementById('initialTemp').value = defaultParameters.simulation.initial_temperature;
    document.getElementById('includePower').checked = defaultParameters.simulation.include_power_model;
    document.getElementById('includeStress').checked = defaultParameters.simulation.include_stress_model;
    document.getElementById('saveResults').checked = defaultParameters.simulation.save_results;
    
    // Reset advanced parameters
    document.getElementById('pressureC1').value = defaultParameters.advanced.pressure.C1;
    document.getElementById('pressureBeta').value = defaultParameters.advanced.pressure.beta;
    document.getElementById('pressureTau').value = defaultParameters.advanced.pressure.tau_p;
    document.getElementById('tempA1').value = defaultParameters.advanced.temperature.a1;
    document.getElementById('tempA2').value = defaultParameters.advanced.temperature.a2;
    document.getElementById('tempTau').value = defaultParameters.advanced.temperature.tau_t;
    document.getElementById('stressKSurface').value = defaultParameters.advanced.stress.k_surface;
    document.getElementById('stressKBore').value = defaultParameters.advanced.stress.k_bore;
    document.getElementById('stressLimit').value = defaultParameters.advanced.stress.stress_limit;
    document.getElementById('safetyMargin').value = defaultParameters.advanced.stress.safety_margin;
    document.getElementById('powerEfficiency').value = defaultParameters.advanced.power.efficiency;
    document.getElementById('powerResponseTime').value = defaultParameters.advanced.power.response_time;
    
    console.log('✅ All parameters reset to defaults');
    showNotification('All parameters reset to default values', 'success');
    
    // Update preview with new defaults
    updatePreviewCharts();
}
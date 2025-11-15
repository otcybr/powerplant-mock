// Event handlers and UI interactions

// Update metrics display
function updateMetricsDisplay(metrics) {
    if (!metrics) return;
    
    // Update metric cards with actual data
    if (metrics.max_pressure) {
        document.getElementById('metricMaxPressure').textContent = metrics.max_pressure.toFixed(3);
    }
    if (metrics.max_temperature) {
        document.getElementById('metricMaxTemperature').textContent = metrics.max_temperature.toFixed(1);
    }
    if (metrics.max_stress) {
        document.getElementById('metricPeakStress').textContent = metrics.max_stress.toFixed(1);
    }
    if (metrics.rise_time) {
        document.getElementById('metricRiseTime').textContent = metrics.rise_time.toFixed(1);
    }
}

// Update model parameter displays
function updateModelParameterDisplays(advancedParams, metrics) {
    if (!advancedParams || !metrics) return;
    
    // Update pressure model parameters
    if (document.getElementById('paramC1')) {
        document.getElementById('paramC1').textContent = advancedParams.pressure.C1;
        document.getElementById('paramBeta').textContent = advancedParams.pressure.beta;
        document.getElementById('paramTauP').textContent = advancedParams.pressure.tau_p + ' s';
        document.getElementById('paramMaxPressure').textContent = (metrics.max_pressure || 0).toFixed(3) + ' pu';
        document.getElementById('paramOvershoot').textContent = calculateOvershoot(metrics) + '%';
        document.getElementById('paramSettlingTime').textContent = (metrics.rise_time || 0).toFixed(1) + ' s';
    }
    
    // Update temperature model parameters
    if (document.getElementById('paramA1')) {
        document.getElementById('paramA1').textContent = advancedParams.temperature.a1;
        document.getElementById('paramA2').textContent = advancedParams.temperature.a2;
        document.getElementById('paramTauT').textContent = advancedParams.temperature.tau_t + ' s';
        document.getElementById('paramMaxTemp').textContent = (metrics.max_temperature || 0).toFixed(1) + ' °C';
        document.getElementById('paramTempRise').textContent = calculateTempRise(metrics) + ' °C';
        document.getElementById('paramThermalTau').textContent = (advancedParams.temperature.tau_t || 0).toFixed(1) + ' s';
    }
    
    // Update stress model parameters
    if (document.getElementById('paramKSurface') && metrics.max_stress) {
        document.getElementById('paramKSurface').textContent = advancedParams.stress.k_surface;
        document.getElementById('paramKBore').textContent = advancedParams.stress.k_bore;
        document.getElementById('paramStressLimit').textContent = advancedParams.stress.stress_limit + ' MPa';
        document.getElementById('paramSafetyMargin').textContent = advancedParams.stress.safety_margin + ' MPa';
        document.getElementById('paramMaxSurfaceStress').textContent = (metrics.max_stress || 0).toFixed(1) + ' MPa';
        document.getElementById('paramMaxBoreStress').textContent = ((metrics.max_stress || 0) * 0.93).toFixed(1) + ' MPa';
    }
}

// Helper functions for calculations
function calculateOvershoot(metrics) {
    if (!metrics.max_pressure) return '0.0';
    const overshoot = ((metrics.max_pressure - 1.0) / 0.2) * 100;
    return Math.max(0, overshoot).toFixed(1);
}

function calculateTempRise(metrics) {
    if (!metrics.max_temperature) return '0.0';
    return (metrics.max_temperature - 500).toFixed(1);
}

// Simulation button handler
document.getElementById('runSimulation').addEventListener('click', function() {
    const button = this;
    const originalText = button.innerHTML;
    
    // Show loading state
    button.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Running Simulation...';
    button.disabled = true;
    
    // Show loading state on charts
    showChartLoadingStates();
    
    // Get all parameters
    const simulationParams = getSimulationParameters();
    const advancedParams = getAdvancedParameters();
    
    // REAL API CALL
    fetch('/api/v1/simulate', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(simulationParams)
    })
    .then(response => {
         console.log('🔍 API Response Status:', response.status);
         console.log('🔍 API Response Headers:', response.headers);     


        if (!response.ok) {
            throw new Error(`API error: ${response.status} ${response.statusText}`);
        }
        return response.json();
    })
    .then(data => {
        button.innerHTML = '<i class="fas fa-check-circle me-2"></i>Simulation Complete!';
        // Update charts with real API data
        updateAllChartsWithData(data, advancedParams);
        showNotification('Simulation completed successfully!', 'success');
        
        setTimeout(() => {
            button.innerHTML = originalText;
            button.disabled = false;
        }, 1500);
    })
    .catch(error => {
        console.error('❌ API Failed:', error);
        button.innerHTML = '<i class="fas fa-exclamation-triangle me-2"></i>Simulation Failed';
        showNotification(`Simulation failed: ${error.message}`, 'error');
        setTimeout(() => {
            button.innerHTML = originalText;
            button.disabled = false;
            showChartLoadingStates(); // This might be keeping loading state
        }, 2000);
    });
});

// Reset parameters button handler
document.getElementById('resetParams').addEventListener('click', function() {
    resetAllParameters();
});

// Enhanced API error handling
async function callAPI(endpoint, options = {}) {
    try {
        const response = await fetch(endpoint, {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        });
        
        if (!response.ok) {
            const errorText = await response.text();
            throw new Error(`API error (${response.status}): ${errorText}`);
        }
        
        return await response.json();
    } catch (error) {
        console.error('API call failed:', error);
        showNotification(`API Error: ${error.message}`, 'error');
        throw error;
    }
}

// Health check function
async function checkAPIHealth() {
    try {
        const response = await fetch('/health');
        if (response.ok) {
            const health = await response.json();
            console.log('✅ API Health:', health);
            return true;
        }
    } catch (error) {
        console.error('❌ API Health check failed:', error);
        showNotification('API server is not responding', 'error');
        return false;
    }
}

// Load simulation history from backend
async function loadSimulationHistory() {
    try {
        const response = await fetch('/api/v1/simulations');
        if (!response.ok) {
            throw new Error(`API error: ${response.status}`);
        }
        const simulations = await response.json();
        
        console.log('Available simulations:', simulations);
        
        if (simulations.length > 0) {
            showNotification(`Loaded ${simulations.length} previous simulations`, 'info');
        }
        
        return simulations;
        
    } catch (error) {
        console.error('Failed to load simulation history:', error);
        return [];
    }
}

// Add export functionality
function initializeExportButton() {
    // Create export button in the UI
    const exportButton = document.createElement('button');
    exportButton.className = 'btn btn-outline-primary mt-3';
    exportButton.innerHTML = '<i class="fas fa-download me-2"></i>Export Results';
    exportButton.id = 'exportResults';
    
    // Add to the status indicator section
    const statusIndicator = document.querySelector('.status-indicator');
    if (statusIndicator) {
        statusIndicator.parentNode.insertBefore(exportButton, statusIndicator.nextSibling);
    }
    
    // Add click handler
    exportButton.addEventListener('click', function() {
        const sampleData = generateSampleData();
        exportSimulationData({
            simulation_id: 'export_' + Date.now(),
            timestamp: new Date().toISOString(),
            parameters: getSimulationParameters(),
            advanced_parameters: getAdvancedParameters(),
            data: sampleData
        });
    });
}

// Export simulation data
function exportSimulationData(simulationData) {
    if (!simulationData) {
        showNotification('No simulation data to export', 'error');
        return;
    }
    
    const dataStr = JSON.stringify(simulationData, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    
    const url = URL.createObjectURL(dataBlob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `simulation_${simulationData.simulation_id || Date.now()}.json`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
    
    showNotification('Simulation data exported successfully!', 'success');
}


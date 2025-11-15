// Global state
window.appState = {
    currentSimulationData: null,
    advancedParams: {}
};

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    initializeEventListeners();
});

function initializeEventListeners() {
    // Simulation button
    document.addEventListener('click', function(e) {
        if (e.target.id === 'runSimulation') {
            runSimulation();
        }
        if (e.target.id === 'resetParams') {
            resetParameters();
        }
    });
}

async function runSimulation() {
    const button = document.getElementById('runSimulation');
    const originalText = button.innerHTML;
    
    button.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Running...';
    button.disabled = true;
    
    // Update status
    updateStatus('running', 'Running simulation...');
    
    try {
        const simulationParams = getSimulationParameters();
        const advancedParams = getAdvancedParameters();
        
        console.log('Sending simulation request:', simulationParams);
        
        const response = await fetch('/api/v1/simulate', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(simulationParams)
        });
        
        if (!response.ok) throw new Error(`API error: ${response.status}`);
        
        const data = await response.json();
        console.log('Simulation successful:', data);
        
        window.appState.currentSimulationData = data;
        window.appState.advancedParams = advancedParams;
        
        // Update all displays
        updateAllDisplays(data, advancedParams);
        
        button.innerHTML = '<i class="fas fa-check-circle me-2"></i>Success!';
        updateStatus('success', 'Simulation completed');
        
    } catch (error) {
        console.error('Simulation failed:', error);
        button.innerHTML = '<i class="fas fa-exclamation-triangle me-2"></i>Failed';
        updateStatus('error', 'Simulation failed: ' + error.message);
        
        // Use fallback data for testing
        const fallbackData = generateFallbackData();
        window.appState.currentSimulationData = fallbackData;
        updateAllDisplays(fallbackData, getAdvancedParameters());
    }
    
    setTimeout(() => {
        button.innerHTML = originalText;
        button.disabled = false;
    }, 2000);
}

function updateAllDisplays(data, advancedParams) {
    // Send data to all iframe displays
    const iframes = document.querySelectorAll('iframe');
    iframes.forEach(iframe => {
        iframe.contentWindow.postMessage({
            type: 'SIMULATION_DATA_UPDATE',
            data: data,
            params: advancedParams
        }, '*');
    });
}

function updateStatus(status, message) {
    const indicator = document.querySelector('.status-indicator');
    const dot = indicator.querySelector('.status-dot');
    
    const statusConfig = {
        running: { bg: 'bg-warning', text: 'Running simulation...' },
        success: { bg: 'bg-success', text: 'Simulation completed' },
        error: { bg: 'bg-danger', text: message }
    };
    
    dot.className = `status-dot ${statusConfig[status].bg} rounded-circle me-2`;
    indicator.querySelector('strong').textContent = statusConfig[status].text;
}

function getSimulationParameters() {
    return {
        initial_load: parseFloat(document.getElementById('initialLoad').value),
        final_load: parseFloat(document.getElementById('finalLoad').value),
        duration: parseInt(document.getElementById('duration').value),
        time_step: 1.0,
        scenario_type: document.getElementById('scenarioType').value,
        initial_temperature: 500,
        include_power_model: document.getElementById('includePower').checked,
        include_stress_model: document.getElementById('includeStress').checked,
        save_results: false
    };
}

function getAdvancedParameters() {
    return {
        pressure: {
            C1: parseFloat(document.getElementById('pressureC1')?.value || 200),
            beta: parseFloat(document.getElementById('pressureBeta')?.value || 1.5)
        },
        temperature: {
            a1: parseFloat(document.getElementById('tempA1')?.value || 1.5),
            a2: parseFloat(document.getElementById('tempA2')?.value || 0.8)
        }
    };
}

function resetParameters() {
    document.getElementById('initialLoad').value = 0.4;
    document.getElementById('finalLoad').value = 0.9;
    document.getElementById('duration').value = 300;
    document.getElementById('scenarioType').value = 'ramp';
    document.getElementById('includePower').checked = true;
    document.getElementById('includeStress').checked = true;
}

function generateFallbackData() {
    return {
        simulation_id: 'test_sim_123',
        time: [0, 1, 2, 3, 4, 5],
        load_profile: [0.4, 0.5, 0.6, 0.7, 0.8, 0.9],
        power_output: [0.38, 0.48, 0.58, 0.68, 0.78, 0.88],
        pressure: [0.8, 0.85, 0.9, 0.95, 1.0, 1.02],
        temperature: [500, 510, 520, 530, 540, 542],
        metrics: {
            max_pressure: 1.024,
            max_temperature: 542.6,
            peak_stress: 189.3,
            rise_time: 45.2
        }
    };
}
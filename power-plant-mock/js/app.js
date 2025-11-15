// Main application initialization

// Initialize the entire application
async function initializeApplication() {
    console.log('🚀 Power Plant Simulator Initializing...');
    
    try {
        // First load all HTML components
        await loadAllComponents();
        
        // Wait for DOM to be fully ready
        await new Promise(resolve => setTimeout(resolve, 500));
        
        // Re-initialize event listeners after HTML loads
        reinitializeEventListeners();
        
        // Check API health
        await checkAPIHealth();
        
        // Load simulation history
        await loadSimulationHistory();
        
        // Initialize parameter listeners
        initializeParameterListeners();
        initializeSimulationParameterListeners();
        
        // Initialize export button
        initializeExportButton();
        
        // Generate initial preview with current parameters
        const simulationParams = getSimulationParameters();
        const advancedParams = getAdvancedParameters();
        console.log('📊 Initial parameters:', simulationParams);
        
        const previewData = generatePreviewData(simulationParams, advancedParams);
        
        // Initialize all charts
        initializeAllCharts(previewData, advancedParams);
        
        // Add resize handler
        window.addEventListener('resize', handleResize);
        
        // Handle tab changes for chart resizing
        const tabTriggers = document.querySelectorAll('[data-bs-toggle="tab"]');
        tabTriggers.forEach(tab => {
            tab.addEventListener('shown.bs.tab', function() {
                setTimeout(handleResize, 100);
            });
        });
        
        // Hide loading screen, show main app
        document.getElementById('loadingScreen').classList.add('d-none');
        document.getElementById('mainApp').classList.remove('d-none');
        
        console.log('✅ Power Plant Simulator fully initialized');
        showNotification('Simulator ready! Change parameters to see real-time preview.', 'success');
        
    } catch (error) {
        console.error('❌ Application initialization failed:', error);
        document.getElementById('loadingScreen').classList.add('d-none');
        document.getElementById('errorBoundary').classList.remove('d-none');
        showNotification('Failed to initialize application', 'error');
    }
}

// Re-initialize event listeners after HTML loads
function reinitializeEventListeners() {
    console.log('🔄 Re-initializing event listeners...');
    
    // Remove any existing listeners first
    const runButton = document.getElementById('runSimulation');
    const resetButton = document.getElementById('resetParams');
    
    if (runButton) {
        // Clone and replace to remove existing listeners
        const newRunButton = runButton.cloneNode(true);
        runButton.parentNode.replaceChild(newRunButton, runButton);
        
        // Re-attach simulation button listener
        document.getElementById('runSimulation').addEventListener('click', handleSimulationRun);
        console.log('✅ Run Simulation listener attached');
    } else {
        console.error('❌ Run Simulation button not found');
    }
    
    if (resetButton) {
        // Clone and replace to remove existing listeners
        const newResetButton = resetButton.cloneNode(true);
        resetButton.parentNode.replaceChild(newResetButton, resetButton);
        
        // Re-attach reset button listener
        document.getElementById('resetParams').addEventListener('click', handleResetParameters);
        console.log('✅ Reset Parameters listener attached');
    } else {
        console.error('❌ Reset Parameters button not found');
    }
    
    console.log('✅ Event listeners re-initialized');
}

// Simulation run handler
function handleSimulationRun() {
    const button = this;
    const originalText = button.innerHTML;
    
    console.log('🎯 Run Simulation button clicked!');
    
    // Show loading state
    button.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Running Simulation...';
    button.disabled = true;
    
    // Show loading state on charts
    showChartLoadingStates();
    
    // Get all parameters
    const simulationParams = getSimulationParameters();
    const advancedParams = getAdvancedParameters();
    
    console.log('📤 Sending simulation request:', simulationParams);
    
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
        console.log('🔍 API Response OK:', response.ok);
        
        if (!response.ok) {
            throw new Error(`API error: ${response.status} ${response.statusText}`);
        }
        return response.json();
    })
    .then(data => {
        console.log('✅ API Success - Data received:', {
            simulation_id: data.simulation_id,
            time_points: data.time ? data.time.length : 0,
            metrics: data.metrics
        });
        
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
        console.error('❌ Simulation failed:', error);
        button.innerHTML = '<i class="fas fa-exclamation-triangle me-2"></i>Simulation Failed';
        showNotification(`Simulation failed: ${error.message}`, 'error');
        
        // Clear loading states on error
        const previewData = generatePreviewData(simulationParams, advancedParams);
        initializeAllCharts(previewData, advancedParams);
        
        setTimeout(() => {
            button.innerHTML = originalText;
            button.disabled = false;
        }, 2000);
    });
}

// Reset parameters handler
function handleResetParameters() {
    console.log('🔄 Reset Parameters button clicked!');
    resetAllParameters();
}

// Initialize on load
document.addEventListener('DOMContentLoaded', function() {
    console.log('📄 DOM Content Loaded - Starting application...');
    initializeApplication();
});

// Global error handler for uncaught errors
window.addEventListener('error', function(e) {
    console.error('🌐 Global error caught:', e.error);
    console.error('🌐 Error details:', e.message, e.filename, e.lineno);
});
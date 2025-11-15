// Main application initialization

// Initialize the entire application
async function initializeApplication() {
    console.log('🚀 Power Plant Simulator Initializing...');
    
    // Check API health
    await checkAPIHealth();
    
    // Load simulation history
    await loadSimulationHistory();
    
    // Initialize advanced parameter listeners
    initializeParameterListeners();
    
    // Initialize simulation parameter listeners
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
    
    console.log('✅ Power Plant Simulator fully initialized');
    showNotification('Simulator ready! Change parameters to see real-time preview.', 'success');
}

// Initialize on load
document.addEventListener('DOMContentLoaded', function() {
    initializeApplication();
});
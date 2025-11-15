// All chart-related functions

// 1. Load and Power Chart
function initializeLoadPowerChart(data) {
    const element = document.getElementById('loadPowerChart');
    if (!element) return;
    
    // Clear previous chart
    element.innerHTML = '';
    
    const series = [
        {}, // Time series
        {
            label: "Load Profile",
            stroke: colors.load,
            width: 2,
            fill: "rgba(52, 152, 219, 0.1)"
        },
        {
            label: "Power Output", 
            stroke: colors.power,
            width: 2,
            dash: [5, 3]
        }
    ];
    
    const chartData = [
        data.time || [],
        data.load || [],
        data.power || data.load.map(l => l * 0.95)
    ];
    
    const opts = {
        title: "Load and Power Dynamics",
        width: element.offsetWidth,
        height: 300,
        series: series,
        scales: {
            x: { time: false },
            y: {
                range: [0, 1.1]
            }
        }
    };
    
    try {
        if (charts.loadPower) {
            charts.loadPower.destroy();
        }
        charts.loadPower = new uPlot(opts, chartData, element);
        updateLegend('loadPowerLegend', series.slice(1));
    } catch (error) {
        console.error('Failed to create load power chart:', error);
        showChartError('loadPowerChart', 'Load and Power Dynamics');
    }
}

// 2. Pressure and Temperature Chart
function initializePressureTempChart(data) {
    const element = document.getElementById('pressureTempChart');
    if (!element) return;
    
    element.innerHTML = '';
    
    const series = [
        {},
        {
            label: "Pressure",
            stroke: colors.pressure,
            width: 2,
            scale: "y"
        },
        {
            label: "Temperature",
            stroke: colors.temperature,
            width: 2,
            scale: "y1"
        }
    ];
    
    const chartData = [
        data.time || [],
        data.pressure || [],
        data.temperature || []
    ];
    
    const opts = {
        title: "Pressure and Temperature Profile",
        width: element.offsetWidth,
        height: 300,
        series: series,
        scales: {
            x: { time: false },
            y: {
                side: 0,
                label: "Pressure (pu)"
            },
            y1: {
                side: 1,
                label: "Temperature (°C)"
            }
        }
    };
    
    try {
        if (charts.pressureTemp) {
            charts.pressureTemp.destroy();
        }
        charts.pressureTemp = new uPlot(opts, chartData, element);
        updateLegend('pressureTempLegend', series.slice(1));
    } catch (error) {
        console.error('Failed to create pressure temperature chart:', error);
        showChartError('pressureTempChart', 'Pressure and Temperature Profile');
    }
}

// 3. Pressure Analysis Chart
function initializePressureAnalysisChart(data) {
    const element = document.getElementById('pressureAnalysisChart');
    if (!element) return;
    
    element.innerHTML = '';
    
    const series = [
        {},
        {
            label: "Pressure",
            stroke: colors.pressure,
            width: 2
        },
        {
            label: "Load Reference",
            stroke: colors.loadReference,
            width: 1,
            dash: [2, 2]
        }
    ];
    
    const chartData = [
        data.time || [],
        data.pressure || [],
        data.load || []
    ];
    
    const opts = {
        title: "Pressure Response to Load Change",
        width: element.offsetWidth,
        height: 300,
        series: series
    };
    
    try {
        if (charts.pressureAnalysis) {
            charts.pressureAnalysis.destroy();
        }
        charts.pressureAnalysis = new uPlot(opts, chartData, element);
        updateLegend('pressureAnalysisLegend', series.slice(1));
    } catch (error) {
        console.error('Failed to create pressure analysis chart:', error);
        showChartError('pressureAnalysisChart', 'Pressure Response to Load Change');
    }
}

// 4. Temperature Analysis Chart
function initializeTemperatureAnalysisChart(data) {
    const element = document.getElementById('temperatureAnalysisChart');
    if (!element) return;
    
    element.innerHTML = '';
    
    const series = [
        {},
        {
            label: "Temperature",
            stroke: colors.temperature,
            width: 2
        }
    ];
    
    const chartData = [
        data.time || [],
        data.temperature || []
    ];
    
    const opts = {
        title: "Temperature Dynamics",
        width: element.offsetWidth,
        height: 300,
        series: series
    };
    
    try {
        if (charts.temperatureAnalysis) {
            charts.temperatureAnalysis.destroy();
        }
        charts.temperatureAnalysis = new uPlot(opts, chartData, element);
        updateLegend('temperatureAnalysisLegend', series.slice(1));
    } catch (error) {
        console.error('Failed to create temperature analysis chart:', error);
        showChartError('temperatureAnalysisChart', 'Temperature Dynamics');
    }
}

// 5. Stress vs Load Chart
function initializeStressLoadChart(data, advancedParams) {
    const element = document.getElementById('stressLoadChart');
    if (!element || !data.surface_stress || data.surface_stress.length === 0) {
        clearChart('stressLoadChart', 'Rotor Stress vs Load Startup');
        return;
    }
    
    element.innerHTML = '';
    
    const series = [
        {},
        {
            label: "Surface Stress",
            stroke: colors.surfaceStress,
            width: 2
        },
        {
            label: "Bore Stress",
            stroke: colors.boreStress,
            width: 2
        },
        {
            label: "Load (scaled)",
            stroke: colors.load,
            width: 1,
            scale: "y1",
            dash: [3, 3]
        }
    ];
    
    const chartData = [
        data.time || [],
        data.surface_stress || [],
        data.bore_stress || [],
        (data.load || []).map(l => l * 200)
    ];
    
    const opts = {
        title: "Rotor Stress vs Load Startup",
        width: element.offsetWidth,
        height: 300,
        series: series,
        scales: {
            x: { time: false },
            y: {
                label: "Stress (MPa)"
            },
            y1: {
                side: 1,
                label: "Load (scaled)"
            }
        }
    };
    
    try {
        if (charts.stressLoad) {
            charts.stressLoad.destroy();
        }
        charts.stressLoad = new uPlot(opts, chartData, element);
        updateLegend('stressLoadLegend', series.slice(1));
    } catch (error) {
        console.error('Failed to create stress load chart:', error);
        showChartError('stressLoadChart', 'Rotor Stress vs Load Startup');
    }
}

// 6. Stress Limits Chart
function initializeStressLimitsChart(data, advancedParams) {
    const element = document.getElementById('stressLimitsChart');
    if (!element || !data.surface_stress || data.surface_stress.length === 0) {
        clearChart('stressLimitsChart', 'Stress Limits and Margins');
        return;
    }
    
    element.innerHTML = '';
    
    const stressLimit = advancedParams.stress.stress_limit || 231.0;
    const safetyMargin = advancedParams.stress.safety_margin || 15.0;
    
    const series = [
        {},
        {
            label: "Surface Stress",
            stroke: colors.surfaceStress,
            width: 2
        },
        {
            label: "Stress Limit",
            stroke: colors.stressLimit,
            width: 2,
            dash: [8, 4]
        },
        {
            label: "Safety Margin", 
            stroke: colors.safetyMargin,
            width: 1,
            dash: [4, 4]
        }
    ];
    
    const chartData = [
        data.time || [],
        data.surface_stress || [],
        (data.time || []).map(() => stressLimit),
        (data.time || []).map(() => stressLimit - safetyMargin)
    ];
    
    const opts = {
        title: "Stress Limits and Margins",
        width: element.offsetWidth,
        height: 300,
        series: series
    };
    
    try {
        if (charts.stressLimits) {
            charts.stressLimits.destroy();
        }
        charts.stressLimits = new uPlot(opts, chartData, element);
        updateLegend('stressLimitsLegend', series.slice(1));
    } catch (error) {
        console.error('Failed to create stress limits chart:', error);
        showChartError('stressLimitsChart', 'Stress Limits and Margins');
    }
}

// Initialize all charts
// Update all charts with new data
function updateAllChartsWithData(apiData, advancedParams) {
    const data = convertAPIDataToUPlot(apiData);
    
    // Force all tabs to be visible temporarily for chart rendering
    forceChartRendering(data, advancedParams, apiData.metrics);
}

// Force chart rendering by temporarily showing all tabs
function forceChartRendering(data, advancedParams, metrics) {
    // Store current active tab
    const activeTab = document.querySelector('.tab-pane.active');
    
    // Show all tab panes temporarily
    const allPanes = document.querySelectorAll('.tab-pane');
    allPanes.forEach(pane => pane.classList.add('active', 'show'));
    
    // Initialize all charts
    initializeAllCharts(data, advancedParams);
    updateMetricsDisplay(metrics);
    updateModelParameterDisplays(advancedParams, metrics);
    
    // Restore original active tab
    allPanes.forEach(pane => pane.classList.remove('active', 'show'));
    if (activeTab) {
        activeTab.classList.add('active', 'show');
    }
    
    // Trigger resize after a brief delay
    setTimeout(handleResize, 100);
}

// Update all charts with new data
// Update all charts with new data
function updateAllChartsWithData(apiData, advancedParams) {
    const data = convertAPIDataToUPlot(apiData);
    
    // Force all tabs to be visible temporarily for chart rendering
    forceChartRendering(data, advancedParams, apiData.metrics);
}

// Force chart rendering by temporarily showing all tabs
function forceChartRendering(data, advancedParams, metrics) {
    // Store current active tab
    const activeTab = document.querySelector('.tab-pane.active');
    
    // Show all tab panes temporarily
    const allPanes = document.querySelectorAll('.tab-pane');
    allPanes.forEach(pane => pane.classList.add('active', 'show'));
    
    // Initialize all charts
    initializeAllCharts(data, advancedParams);
    updateMetricsDisplay(metrics);
    updateModelParameterDisplays(advancedParams, metrics);
    
    // Restore original active tab
    allPanes.forEach(pane => pane.classList.remove('active', 'show'));
    if (activeTab) {
        activeTab.classList.add('active', 'show');
    }
    
    // Trigger resize after a brief delay
    setTimeout(handleResize, 100);
}

// Initialize all charts with error handling - FIXED
function initializeAllCharts(data, advancedParams) {
    console.log('🔄 Initializing ALL charts...');
    
    if (!data) {
        console.log('❌ No data provided to initializeCharts');
        return;
    }
    
    console.log('📊 Data validation complete:', {
        time: data.time ? data.time.length : 0,
        load: data.load ? data.load.length : 0,
        pressure: data.pressure ? data.pressure.length : 0,
        temperature: data.temperature ? data.temperature.length : 0
    });
    
    try {
        // ALWAYS initialize ALL charts regardless of visibility
        
        // Overview Tab Charts
        console.log('📊 Initializing Overview charts...');
        initializeLoadPowerChart(data);
        initializePressureTempChart(data);
        
        // Model Analysis Tab Charts  
        console.log('📊 Initializing Model Analysis charts...');
        initializePressureAnalysisChart(data);
        initializeTemperatureAnalysisChart(data);
        
        // Stress Analysis Tab Charts
        console.log('📊 Initializing Stress Analysis charts...');
        if (data.surface_stress && data.surface_stress.length > 0) {
            initializeStressLoadChart(data, advancedParams);
            initializeStressLimitsChart(data, advancedParams);
        } else {
            console.log('📊 No stress data - clearing stress charts');
            clearChart('stressLoadChart', 'Rotor Stress vs Load Startup');
            clearChart('stressLimitsChart', 'Stress Limits and Margins');
        }
        
        console.log('✅ ALL 6 charts initialized successfully');
        
    } catch (error) {
        console.log('❌ Error during chart initialization:', error.message);
    }
}